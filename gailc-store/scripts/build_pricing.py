#!/usr/bin/env python3
"""Build docs/PRICING.xlsx: landed-cost pricing for every GAILC sell unit, subscriptions and systems.

  python3 scripts/build_pricing.py            # writes docs/PRICING.xlsx (formulas only)
  python3 <xlsx skill>/scripts/recalc.py docs/PRICING.xlsx

Zed's pricing brief (13 Dec 2026):
  selling price = product cost + shipping + estimated CPA + processing + other fees + profit
  shipping      = (85 RMB x weight in kg) + 20 RMB per parcel   (battery goods: 90 RMB/kg, same parcel fee)
  profit        >= 30% of price
  cost + ship   <= 25% of price (can flex for expensive products)
  everything in USD, checked against the market

Every number a reader might change lives on 'Assumptions' (blue text). Every price is a formula, so a new supplier
quote, FX rate, CPA or shipping rate re-prices the whole sheet. Supplier costs are the 1688 listing prices read on
12 Dec 2026 through Zed's connected Apify account (actor hyperbach/1688-products-scraper); no signed URL is kept.
Nothing here sets a price in Shopify: that is gate 2.
"""
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "PRICING.xlsx"
SNAP = ROOT / "docs" / "data" / "pricing_variants.json"   # variant list + SKU plan, frozen from the 12 Dec workbook

F = "Arial"
BLUE = Font(name=F, color="0000FF")
BLACK = Font(name=F)
GREEN = Font(name=F, color="008000")
BOLD = Font(name=F, bold=True)
HEAD = Font(name=F, bold=True, color="FFFFFF")
TITLE = Font(name=F, bold=True, size=14)
INK = PatternFill("solid", fgColor="0E050B")
YELLOW = PatternFill("solid", fgColor="FFFF00")
MIST = PatternFill("solid", fgColor="EEEEEE")
RED = PatternFill("solid", fgColor="F8D7DA")
OK = PatternFill("solid", fgColor="D4EDDA")
AMBER = PatternFill("solid", fgColor="FFF3CD")
THIN = Border(bottom=Side(style="thin", color="D0D0D0"))
WRAP = Alignment(wrap_text=True, vertical="top")
USD = '$#,##0.00;($#,##0.00);"-"'
CNY = '"¥"#,##0.00;("¥"#,##0.00);"-"'
PCT = '0.0%;(0.0%);"-"'
KG = '0.00" kg"'

A = "Assumptions"
PB = "'Price build'"

# --------------------------------------------------------------------------------------------------------------
# Inputs. Each tuple: label, value, number format, note (source). Row numbers are fixed: formulas refer to them.
# --------------------------------------------------------------------------------------------------------------
ASSUMPTIONS = [
    # row 4 ...
    ("USD → CNY (¥ per $1)", 6.6806, "0.0000", "ECB reference rate 11 Dec 2026 (api.frankfurter.dev); the Apify 1688 feed used 0.149687 $/¥, the same rate. Update on the day prices go live."),
    ("Shipping rate, general goods and liquids (¥ per kg)", 85, '"¥"0.00', "Zed's formula. Matches the 可蒙-睿明 logistics sheet of 15 Nov 2026, tab 普货，液体, United States, 商派 line."),
    ("Shipping rate, goods with a battery (¥ per kg)", 90, '"¥"0.00', "Same logistics sheet, tab 带电 (battery goods), United States. Used for the powered mist gun."),
    ("Parcel fee (¥ per parcel)", 20, '"¥"0.00', "Zed's formula (+20 RMB). Same on both tabs of the logistics sheet."),
    ("Packing allowance (kg added to each parcel)", 0.05, KG, "Assumption: mailer bag and filler. [CONFIRM] with the forwarder's real packed weights."),
    ("Heaviest parcel the line takes (kg)", 2, KG, "The logistics sheet's weight bands stop at 2 kg. Heavier parcels need another line (mineral litter)."),
    ("Card processing (% of price)", 0.029, PCT, "Shopify Payments, Basic plan, US online card rate."),
    ("Card processing (fixed $ per order)", 0.30, USD, "Shopify Payments, Basic plan, US online card rate."),
    ("Shopify plan ($ per month)", 39, USD, "Basic plan, billed monthly. [CONFIRM] Zed's plan."),
    ("Apps ($ per month)", 100, USD, "Assumption: subscriptions, reviews and email apps. [CONFIRM] once the app list is approved (gate 5)."),
    ("Other fixed costs ($ per month)", 100, USD, "Assumption: domain, email inbox, tools. [CONFIRM]."),
    ("Orders per month (to spread fixed costs)", 300, "#,##0", "Assumption for launch. Fewer orders raise the fixed cost per order."),
    ("Fixed costs per order ($)", "=(B12+B13+B14)/B15", USD, "Formula: (plan + apps + other) ÷ orders."),
    ("Refunds and chargebacks allowance (% of price)", 0.03, PCT, "Assumption. Keeps the 30% profit true after the money-back promise is used. [CONFIRM] guarantee terms."),
    ("Minimum profit (% of price)", 0.30, PCT, "Zed's rule: profit must be 30% minimum."),
    ("Landed-cost cap (cost + shipping ≤ this % of price)", 0.25, PCT, "Zed's rule: product + shipping under 25% of price."),
    ("Price at which the cap may flex ($)", 60, USD, "Zed: the 25% rule can change for expensive products. Proposal: from $60 up. [CONFIRM: Zed]"),
    ("Flexed cap for expensive products (%)", 0.40, PCT, "Proposal. [CONFIRM: Zed]"),
    ("CPA, new customer ($ per first order)", 20, USD, "Assumption for Meta/TikTok cold traffic on a $50 to $90 first order. [CONFIRM] from the ad account after the first 50 purchases."),
    ("CPA, add-on in the same cart ($)", 3, USD, "Assumption: an order bump rides on an order that already paid its CPA."),
    ("CPA, subscription renewal ($)", 1.5, USD, "Assumption: retention email and SMS cost per renewal."),
    ("Expected deliveries per subscriber", 4, "0.0", "Assumption. Spreads the first-order CPA over the plan. [CONFIRM] after 90 days of real subscriptions."),
    ("Charm ending under $100", 0.01, USD, "Prices end in .99."),
    ("Round-up step at $100 and above", 5, USD, "Prices of $100 or more round up to the next $5."),
    ("Price divisor (1 − processing % − refunds % − profit %)", "=1-B10-B17-B18", "0.000", "Formula. Price = (landed + CPA + fixed costs) ÷ this."),
]
# Map label -> cell (B4...)
CELL = {}
for i, (lab, *_rest) in enumerate(ASSUMPTIONS):
    CELL[i] = f"{A}!$B${4 + i}"
FX, GEN, BAT, FEE, ALLOW, MAXKG, PROC, PFIX, _, _, _, _, FIXED, REF, PROFIT, CAP, CAPAT, CAPFLEX, CPA_NEW, CPA_ADD, CPA_REN, NDEL, CHARM, STEP, DIV = (CELL[i] for i in range(len(ASSUMPTIONS)))


def charm(x):
    return f"IF({x}<100,CEILING({x}+{CHARM},1)-{CHARM},CEILING({x},{STEP}))"


# --------------------------------------------------------------------------------------------------------------
# Sell units. Costs are 1688 listing prices (¥, one unit, 12 Dec 2026). Weights are realistic packed weights;
# the 1688 listing weight is kept in the notes where it looked wrong. Market: low = mass retail, high = premium
# DTC (the set a premium brand is judged against). Sources in the 'Market' column.
# --------------------------------------------------------------------------------------------------------------
G_SHOP = "义乌冠鸣宠物用品有限公司 (GAILC main 1688 shop)"
U = [
    # id, product, sell unit, supplier listing, supplier SKU, cost ¥, kg, battery, role, same parcel, mkt lo, mkt hi, market note, notes
    ("O1", "Odor sprayer (dog and cat pages), Mist sprayer", "Powered mist gun + 3 reed refills (3 × 150 mL)", "828800124439", "蓝光雾化枪+苇丛香喷雾*3（猫狗通用）", 92.85, 0.85, "Y", "front-end", "N", 26.39, 55,
     "No US electric odor-mist kit found. Low: cordless sprayer alone $26.39. High: premium odor spray $24.67 (Angry Orange 8 oz concentrate, Chewy autoship) + sprayer.", "Listing weight 650 g looks light for a gun + 450 mL of liquid: 0.85 kg used. [CONFIRM] packed weight. Battery line."),
    ("O2", "Odor sprayer (dog and cat pages)", "Powered mist gun + 6 reed refills (6 × 150 mL)", "808441580448", "雾化枪+苇丛香净味喷雾*6", 142.35, 1.45, "Y", "front-end", "N", 40, 75,
     "As O1, with twice the liquid.", "[CONFIRM] packed weight. Battery line."),
    ("O3", "Odor sprayer refills", "Refill pack, 6 × 150 mL reed scent (900 mL)", "828800124439", "苇丛香喷雾补充装（150ML*6）", 92.65, 1.2, "N", "front-end", "N", 15.49, 57,
     "Low: Skout's Honor 35 oz $15.49. High: probiotic deodorizer 8 oz $12.99 to $14.99, which is $49 to $57 for 900 mL.", "Listing weight 1.2 kg (the 808441580448 copy says 650 g; 900 mL of liquid cannot weigh that)."),
    ("O4", "Pet Odor Pump Spray", "Pump spray, dog formula, 300 mL", "830836602233", "狗狗净味喷雾300ml/瓶", 70.35, 0.36, "N", "front-end", "N", 12.99, 31.36,
     "Low: probiotic deodorizer 8 oz $12.99. High: Angry Orange 24 oz premix $31.36 (Target).", ""),
    ("O5", "Pet Odor Pump Spray", "Pump spray, cat formula, 300 mL", "830836602233", "猫咪净味喷雾300ml/瓶", 66.88, 0.36, "N", "front-end", "N", 12.99, 31.36, "As O4.", ""),
    ("O6", "Pet Odor Pump Spray", "Pump spray 2-pack, 2 × 300 mL", "830836602233", "狗狗净味喷雾300ml*2瓶", 113.5, 0.72, "N", "front-end", "N", 25.98, 56,
     "Two of O4's range, less the premium high's second-bottle saving.", "Subscription unit."),
    ("H1", "Pet Bowl Cleaning Mousse", "Bowl mousse, 300 mL", "1072032236561", "氨基酸清洁慕斯300ml*1（赠丝瓜络百洁布*1）", 79, 0.38, "N", "front-end", "N", 12.99, 17.99,
     "High: PawSono pet bowl cleaner 12 oz $17.99. Low: [CONFIRM] mass-market comparable.", "Other GAILC seller (绍兴市柯桥区净瑞百货商行). This SKU showed 0 stock on 12 Dec 2026. Separate parcel from the main shop."),
    ("H2", "Pet Bowl Cleaning Mousse", "Mousse 300 mL + refill 300 mL", "1072032236561", "氨基酸清洁慕斯300ml*1+补充装300ml*1", 133, 0.72, "N", "front-end", "N", 22, 32, "Two of H1's range, less a second-bottle saving.", "0 stock on 12 Dec 2026."),
    ("H3", "Pet Bowl Cleaning Mousse refills", "Refill pack, 4 × 300 mL", "1072032236561", "氨基酸清洁慕斯补充装300ml*4", 205, 1.35, "N", "front-end", "N", 45, 72, "Four of H1's range.", "Subscription unit. 9,998 in stock."),
    ("P1", "Dog Pee Pads", "Trial pack, 5 pads (size M)", "828821377843", "M码(5片体验装）", 9.15, 0.17, "N", "add-on", "Y", 3, 6, "Assumption: 5-pad trial packs are not sold alone in the US; priced as an order bump.", "Add-on only: ships in the same parcel, so no second parcel fee."),
    ("P2", "Dog Pee Pads", "40 pads, size M, extra thick", "828821377843", "M码（加大加厚40片/包）", 52.85, 1.15, "N", "front-end", "N", 15, 35, "US 40-count pads $15 to $35.", "Listing weight 450 g looks light for 40 thick pads: 1.15 kg used. [CONFIRM]."),
    ("P3", "Dog Pee Pads", "20 pads, size L, extra thick", "828821377843", "L码（加大加厚20片/包）", 51.64, 1.05, "N", "front-end", "N", 15, 35, "As P2.", "[CONFIRM] packed weight."),
    ("D1", "Dental Water (dog, cat): 305 mL and Pet Dental Water 300 mL", "Dental water 2 × 150 mL (300 mL)", "815543017991", "益生菌洁齿水150ml*2【狗狗专用】/【猫咪专用】", 55.12, 0.38, "N", "front-end", "N", 14.99, 35.95,
     "Low: TropiClean 16 oz $14.99 to $18.99. High: PetLab Co. Dental Formula 8 oz $35.95 (Walmart).", "Used for the 305 mL and 300 mL variants until the supplier quotes those bottles. [CONFIRM: supplier cost for the 305 mL pump bottle and the 300 mL Pet Dental Water bottle]"),
    ("D2", "Dental Water (dog, cat)", "Dental water 4 × 150 mL (600 mL)", "815543017991", "猫咪/狗狗益生菌洁齿水150ml*4瓶", 103.42, 0.75, "N", "front-end", "N", 29.98, 65.82,
     "Low: two TropiClean 16 oz. High: PetLab Co. Dental Formula 2-pack (2 × 8 oz) $56.92 to $65.82.", "Subscription unit."),
    ("D3", "Dental Water (dog, cat): 102 mL", "Dental water 1 × 150 mL (cost proxy for the 102 mL bottle)", "1049861360466", "猫咪/狗狗益生菌洁齿水150ml【分销款】", 29, 0.2, "N", "front-end", "N", 9.99, 24,
     "Low: [CONFIRM] small-bottle comparable. High: two-thirds of PetLab's 8 oz price.", "Proxy from another GAILC listing's distributor price. [CONFIRM: supplier cost for the 102 mL bottle]"),
    ("T1", "Pet Toothpaste & Brush Set: toothpaste", "Probiotic toothpaste 80 g + finger cot", "1087865957838", "狗狗/猫咪益生菌牙膏80g（配赠银离子指套*1）", 78.35, 0.12, "N", "front-end", "N", 8.99, 15,
     "Virbac C.E.T. enzymatic toothpaste $8.99 to $15.", "Subscription unit."),
    ("T2", "Pet Toothpaste & Brush Set", "Probiotic toothpaste 80 g + toothbrush", "1087865957838", "小型犬/中大型犬/猫咪益生菌牙膏牙刷套装", 86.45, 0.17, "N", "front-end", "N", 15, 30,
     "Low: Virbac C.E.T. kit $15 to $18. High: BARK Bright dental kit $25 to $30 a month.", ""),
    ("T3", "Pet Toothbrush", "Toothbrush", "1087865957838", "derived: set 86.45 − toothpaste 78.35", 8.10, 0.04, "N", "add-on", "Y", 4, 8, "US pet toothbrushes $4 to $8.", "Cost derived, not quoted. [CONFIRM: supplier cost]. Add-on only."),
    ("T4", "Pet Oral Care Spray", "Oral care spray, 10 mL", "", "", None, 0.05, "N", "front-end", "N", 8, 15, "[CONFIRM] comparable.", "[CONFIRM: supplier cost] Not on the 1688 shop."),
    ("E1", "Pet Ear Cleaner (cat)", "Ear drops, cat, 12 × 3 mL single-use vials", "1080944934437", "猫咪专用耳部次抛滴剂3ml*12", 68.75, 0.07, "N", "front-end", "N", 12.99, 18.95,
     "Low: ear wipes 100 ct $14.99. High: PetLab Co. Clear Ears 4 oz $18.95; Zymox 4 oz $15.50 to $16.99.", "Shopify says 10 vials, the supplier sells 12. [CONFIRM] pack count. This listing has MOQ 2."),
    ("E2", "Pet Ear Cleaner (dog)", "Ear drops, dog, 12 × 5 mL single-use vials", "1080944934437", "狗狗专用耳部次抛滴剂5ml*12", 68.75, 0.09, "N", "front-end", "N", 12.99, 18.95, "As E1.", "As E1."),
    ("E3", "Pet Ear Cleaner (cat)", "Ear drops, cat, 24 × 3 mL", "1080944934437", "猫咪专用耳部次抛滴剂3ml*24", 129.5, 0.11, "N", "front-end", "N", 25.98, 37.9, "Two of E1's range.", "Subscription unit."),
    ("E4", "Pet Ear Cleaner (dog)", "Ear drops, dog, 24 × 5 mL", "1080944934437", "狗狗专用耳部次抛滴剂5ml*24", 129.5, 0.15, "N", "front-end", "N", 25.98, 37.9, "Two of E1's range.", "Subscription unit."),
    ("W1", "Pocket Grooming Wipes", "Glove wipes, 1 pack of 10 (100 g, extra thick)", "782331212137", "1包10只（100g超厚无香）", 18.6, 0.09, "N", "add-on", "N", 6.99, 9.99,
     "US glove wipes: 24-pack $16.99, so 10 for about $7 to $10.", "Other GAILC seller, separate parcel. Stock showed 10 on 12 Dec 2026. [CONFIRM] supply."),
    ("W2", "Pocket Grooming Wipes", "Glove wipes, 3 packs of 10", "782331212137", "【推荐】3包30只（100g无香）", 36.8, 0.2, "N", "front-end", "N", 16.99, 22, "As W1 for 30.", "Subscription unit."),
    ("W3", "Pocket Grooming Wipes", "Glove wipes, 6 packs of 10", "782331212137", "【囤货可用半年】6包60只(100g无香)", 66.7, 0.38, "N", "front-end", "N", 30, 44, "As W1 for 60.", ""),
    ("F1", "Pet Finger Wipes", "Finger wipes, 40 (20 packets)", "", "", None, 0.15, "N", "front-end", "N", 9.99, 16.99, "Ear and eye finger wipes 50 ct $14.99 to $16.99.", "[CONFIRM: supplier cost] Not found on 1688."),
    ("S1", "Dog Shampoo & Conditioner", "Shampoo 350 mL", "1087176455297", "狗狗净澈沐浴露350ml", 100, 0.42, "N", "front-end", "N", 17, 20, "Premium dog shampoo $17 to $20.", "Other GAILC seller, separate parcel."),
    ("S2", "Dog Shampoo & Conditioner", "Conditioner 250 mL", "1087176455297", "狗狗蓬松柔顺护毛素250ml", 110, 0.31, "N", "front-end", "N", 17, 20, "As S1.", ""),
    ("S3", "Dog Shampoo & Conditioner", "Shampoo 350 mL + conditioner 250 mL set", "1087176455297", "净澈柔顺套组（长毛推荐）", 180, 0.9, "N", "front-end", "N", 34, 74, "Earthbath shampoo and conditioner sets $54 to $74.", "Listing weight 0.9 kg."),
    ("B1", "Waterless Bath Spray", "No-rinse spray, 2 × 100 mL (cost proxy for the 200 mL can)", "829007764331", "免洗清洁喷雾100ml/瓶 × 2", 61.32, 0.28, "N", "front-end", "N", 7, 20, "US waterless shampoo $7 to $20.", "The Shopify item is a 200 mL pressurized can. Air parcel lines usually refuse aerosols. [CONFIRM: can or pump bottle, and whether this line takes it]"),
    ("L1", "Mineral Clumping Cat Litter", "Mineral litter 4 kg (2 bags)", "829704728269", "钠基矿砂8斤【两包装】", 36.85, 4.0, "N", "front-end", "N", 8, 30, "US clumping litter; PrettyLitter $24 to $29.99 a month.", "Over the 2 kg parcel limit: cannot ship on this line. Needs US stock."),
    ("L2", "Mineral Clumping Cat Litter", "Mineral litter 8 kg (4 bags)", "829704728269", "钠基矿砂16斤【4包装】", 68.53, 8.0, "N", "front-end", "N", 15, 40, "As L1.", "Over the 2 kg parcel limit."),
    ("L3", "Cat Litter Companion", "Litter companion, 5 × 100 g sachets", "829704728269", "珍香猫砂伴侣【100g*5袋】", 33.85, 0.53, "N", "front-end", "N", 7.99, 14.99, "Litter deodorizer $3 to $8; probiotic litter spray $14.99.", "Subscription unit."),
    ("L4", "Folding Litter Box (small)", "Folding litter box 40 cm + scoop", "829044280457", "40cm*40cm*15cm（附带猫砂铲）", 58.35, 0.95, "N", "front-end", "N", 15, 35, "Foldable litter boxes $15 to $35.", "No listing weight: 0.95 kg used. [CONFIRM]."),
    ("L5", "Folding Litter Box (large)", "Folding litter box 45 cm + scoop", "829044280457", "45cm*45cm*15cm（附带猫砂铲）", 73.65, 1.15, "N", "front-end", "N", 15, 70, "Foldable litter boxes $15 to $35; premium $70.", "[CONFIRM] packed weight."),
    ("N1", "Liquid Probiotic (cat)", "Liquid probiotic, cat, 6 × 3 mL", "828762774212", "3ml*6支装【猫咪专用】", 56.33, 0.06, "N", "front-end", "N", 30.99, 35.95,
     "Per 30-day supply: FortiFlora 30 ct $30.99, PetLab Co. probiotic chews 30 ct $35.95. Days per pack depend on the serving size.", "[CONFIRM: serving size] decides how many days a pack lasts, so the market check is not like for like yet."),
    ("N2", "Liquid Probiotic (cat)", "Liquid probiotic, cat, 12 × 3 mL", "828762774212", "3ml*12支装【猫咪专用】", 69.52, 0.10, "N", "front-end", "N", 30.99, 35.95, "As N1.", "Subscription unit."),
    ("N3", "Liquid Probiotic (dog)", "Liquid probiotic, dog, 6 × 6 mL", "828762774212", "6ml*6支装【狗狗专用】", 107.75, 0.09, "N", "front-end", "N", 30.99, 35.95, "As N1.", ""),
    ("N4", "Liquid Probiotic (dog)", "Liquid probiotic, dog, 12 × 6 mL", "828762774212", "6ml*12支装【狗狗专用】", 117.65, 0.16, "N", "front-end", "N", 30.99, 57.52, "Low as N1. High: PetLab Co. probiotic chews 60 ct $57.52.", "Subscription unit."),
    ("R1", "Baked Chicken Dog Treats", "Treats 100 g", "", "", None, 0.15, "N", "front-end", "N", 8, 15, "[CONFIRM] comparable.", "[CONFIRM: supplier cost]"),
    ("R2", "Baked Duck Dog Treats", "Treats 100 g", "", "", None, 0.15, "N", "front-end", "N", 8, 15, "[CONFIRM] comparable.", "[CONFIRM: supplier cost]"),
    ("R3", "Baked Duck & Sweet Potato Dog Treats", "Treats, net weight [CONFIRM]", "", "", None, 0.15, "N", "front-end", "N", 8, 15, "[CONFIRM] comparable.", "[CONFIRM: supplier cost and net weight]"),
]

# Subscriptions: id, product, ships each time, build id, every N weeks, market comparison, first-box bonus
SUBS = [
    ("SUB-ODOR", "Odor sprayer refills", "6 × 150 mL reed refills", "O3", 8, "Probiotic deodorizer 8 oz $12.99 to $14.99 ($49 to $57 per 900 mL).", "Spare nozzle cap + spot-routine card [CONFIRM: supplier can add]"),
    ("SUB-PUMP", "Pet Odor Pump Spray", "2 × 300 mL pump spray", "O6", 8, "Angry Orange 24 oz premix $31.36.", "Litter-corner routine card"),
    ("SUB-DW", "Dental Water (dog or cat)", "4 × 150 mL dental water", "D2", 8, "PetLab Co. Dental Formula autoship $32.36 per 8 oz ($65 for 474 mL).", "Water-bowl measuring cup [CONFIRM: supplier can add]"),
    ("SUB-PASTE", "Pet toothpaste", "Probiotic toothpaste 80 g + finger cot", "T1", 8, "BARK Bright dental kit $25 to $30 a month.", "A toothbrush in the first box (T3)"),
    ("SUB-EAR-C", "Pet Ear Cleaner (cat)", "24 × 3 mL ear drops", "E3", 12, "PetLab Co. Clear Ears autoship $18.95 per 4 oz.", "Cotton pads + weekly ear-check card"),
    ("SUB-EAR-D", "Pet Ear Cleaner (dog)", "24 × 5 mL ear drops", "E4", 12, "As above.", "Cotton pads + weekly ear-check card"),
    ("SUB-PROB-C", "Liquid Probiotic (cat)", "12 × 3 mL vials", "N2", 4, "FortiFlora 30 ct $30.99; PetLab Co. probiotic chews $35.95.", "Feeding log card"),
    ("SUB-PROB-D", "Liquid Probiotic (dog)", "12 × 6 mL vials", "N4", 4, "PetLab Co. probiotic chews 60 ct $57.52.", "Feeding log card"),
    ("SUB-WIPES", "Pocket Grooming Wipes", "3 packs of 10 glove wipes", "W2", 4, "Glove wipes 24-pack $16.99.", "Leash-clip wipe pouch [CONFIRM: sourcing]"),
    ("SUB-PADS", "Dog Pee Pads", "40 pads, size M", "P2", 4, "Chewy autoship pads 40 ct $15 to $35.", "5-pad trial pack for the car (P1)"),
    ("SUB-LITTER", "Cat Litter Companion", "5 × 100 g sachets", "L3", 4, "Probiotic litter spray $14.99; PrettyLitter $24 a month.", "Scoop-day reminder card"),
    ("SUB-MOUSSE", "Pet Bowl Cleaning Mousse", "4 × 300 mL refills", "H3", 12, "PawSono 12 oz $17.99 each.", "Foam pump head (the supplier's own repeat-order gift, 复购送泵头)"),
    ("SUB-COAT", "Dog Shampoo", "Shampoo 350 mL", "S1", 8, "Premium dog shampoo $17 to $20.", "Rubber bath brush [CONFIRM: sourcing]"),
    ("SUB-BATH", "Waterless Bath Spray", "200 mL no-rinse spray", "B1", 8, "[CONFIRM: premium waterless spray comparable]", "None proposed"),
    ("SUB-ORAL", "Pet Oral Care Spray", "10 mL oral spray", "T4", 4, "[CONFIRM: comparable]", "None proposed"),
    ("SUB-FWIPES", "Pet Finger Wipes", "40 finger wipes", "F1", 6, "[CONFIRM: comparable]", "None proposed"),
    ("SUB-TREATS", "Baked dog treats", "One 100 g pack, any flavour", "R1", 4, "[CONFIRM: comparable]", "None proposed"),
]

# Systems (one CPA, one parcel): id, name, page it leads, contents text, component ids
SYSTEMS = [
    ("SYS-1", "Fresh Home Starter System", "Odor sprayer pages", "Mist gun + 3 refills, plus a 300 mL pump spray for the litter or crate corner", ["O1", "O4"]),
    ("SYS-2", "Fresh Breath System (dog)", "Dental water, toothpaste", "Toothpaste + brush set, plus dental water 2 × 150 mL", ["T2", "D1"]),
    ("SYS-3", "Fresh Breath System (cat)", "Cat dental water, toothpaste", "Toothpaste + brush set, plus cat dental water 2 × 150 mL", ["T2", "D1"]),
    ("SYS-4", "Clean Litter Corner", "Litter box, litter companion", "Folding box 40 cm + scoop, litter companion 5 × 100 g, cat pump spray 300 mL", ["L4", "L3", "O5"]),
    ("SYS-5", "New Puppy Home Kit", "Pee pads", "40 pads size M, dog pump spray 300 mL", ["P2", "O4"]),
    ("SYS-6", "Clean Ears Routine (dog)", "Ear cleaner", "Ear drops 12 × 5 mL plus no-rinse spray 2 × 100 mL", ["E2", "B1"]),
    ("SYS-7", "Gut + Mouth Daily (cat)", "Probiotic, cat dental water", "Cat probiotic 12 × 3 mL, cat dental water 2 × 150 mL", ["N2", "D1"]),
]

# Old Pricing sheet: variant -> sell-unit id (None = no price: REMOVE / MERGE)
VARIANT_MAP = {
    ("gailc-dog-odor-spray", "Sprayer with two reed-scent refills"): ("O1", "Change pack to gun + 3 refills (the supplier ships 3, not 2) (gate 3)"),
    ("gailc-dog-odor-spray", "Three reed-scent refills"): ("O3", "Change pack to 6 refills, the subscription unit (gate 3)"),
    ("gailc-refillable-pet-odor-sprayer", "Sprayer with two reed-scent refills"): ("O1", "Change pack to gun + 3 refills (gate 3)"),
    ("gailc-refillable-pet-odor-sprayer", "Three reed-scent refills"): ("O3", "Change pack to 6 refills (gate 3)"),
    ("gailc-pet-odor-pump-spray", "Cat home"): ("O5", ""),
    ("gailc-pet-odor-pump-spray", "Dog home"): ("O4", ""),
    ("gailc-pet-odor-mist-sprayer", "Default Title"): ("O1", "[CONFIRM] same gun as O1"),
    ("gailc-pet-bowl-cleaning-mousse", "300 mL"): ("H1", "Supplier SKU at 0 stock: [CONFIRM] supply"),
    ("gailc-dog-pee-pads", "Trial pack"): ("P1", "Sell as an order bump only"),
    ("gailc-dog-pee-pads", "Standard pack"): ("P2", "40 × M chosen"),
    ("gailc-cat-dental-water", "102 mL"): ("D3", "Cost proxy"),
    ("gailc-cat-dental-water", "305 mL"): ("D1", "Cost proxy"),
    ("gailc-dog-dental-water", "102 mL"): ("D3", "Cost proxy"),
    ("gailc-dog-dental-water", "305 mL"): ("D1", "Cost proxy"),
    ("gailc-pet-dental-water", "Cat"): ("D1", "Cost proxy"),
    ("gailc-pet-dental-water", "Dog"): ("D1", "Cost proxy"),
    ("gailc-pet-oral-care-spray", "Default Title"): ("T4", ""),
    ("gailc-pet-toothbrush", "Default Title"): ("T3", "Sell as an order bump"),
    ("gailc-pet-toothpaste-and-brush-set", "Cat toothpaste"): ("T1", ""),
    ("gailc-pet-toothpaste-and-brush-set", "Dog toothpaste"): ("T1", ""),
    ("gailc-pet-toothpaste-and-brush-set", "Toothpaste & brush"): ("T2", ""),
    ("gailc-pet-ear-cleaner", "Cat · 10 × 3 mL"): ("E1", "Supplier pack is 12 vials"),
    ("gailc-pet-ear-cleaner", "Dog · 10 × 5 mL"): ("E2", "Supplier pack is 12 vials"),
    ("gailc-pet-finger-wipes", "Default Title"): ("F1", ""),
    ("gailc-pocket-grooming-wipes", "10 wipes"): ("W1", "Add a 3-pack variant for the subscription (gate 3)"),
    ("gailc-dog-shampoo-and-conditioner", "Shampoo"): ("S1", ""),
    ("gailc-dog-shampoo-and-conditioner", "Conditioner"): ("S2", ""),
    ("gailc-dog-shampoo-and-conditioner", "Shampoo & conditioner"): ("S3", ""),
    ("gailc-waterless-bath-spray", "200 mL"): ("B1", "Aerosol on air parcel: [CONFIRM]"),
    ("gailc-mineral-clumping-cat-litter", "4 kg"): ("L1", "Not shippable on this line"),
    ("gailc-mineral-clumping-cat-litter", "20 kg"): ("L2", "Not shippable on this line"),
    ("gailc-cat-litter-companion", "Default Title"): ("L3", ""),
    ("gailc-folding-litter-box", "Small"): ("L4", "Scoop included"),
    ("gailc-folding-litter-box", "Large"): ("L5", "Scoop included"),
    ("gailc-liquid-probiotic-for-pets", "Cat · 6 × 3 mL"): ("N1", "Add 12-vial variant for the subscription (gate 3)"),
    ("gailc-liquid-probiotic-for-pets", "Dog · 6 × 6 mL"): ("N3", "Add 12-vial variant for the subscription (gate 3)"),
    ("gailc-baked-chicken-dog-treats", "Default Title"): ("R1", ""),
    ("gailc-baked-duck-dog-treats", "Default Title"): ("R2", ""),
    ("gailc-baked-duck-and-sweet-potato-dog-treats", "Default Title"): ("R3", ""),
}


def head(ws, row, labels, widths):
    for c, (lab, w) in enumerate(zip(labels, widths), 1):
        cell = ws.cell(row=row, column=c, value=lab)
        cell.font, cell.fill, cell.alignment = HEAD, INK, Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.row_dimensions[row].height = 44
    ws.freeze_panes = ws.cell(row=row + 1, column=3)


def put(ws, r, c, v, font=BLACK, fmt=None, fill=None, wrap=False):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = font
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill
    if wrap:
        cell.alignment = WRAP
    cell.border = THIN
    return cell


def read_old():
    """Variant rows and the SKU plan. First run: read them from the 12 Dec workbook and freeze them to SNAP."""
    import json
    if SNAP.exists():
        d = json.loads(SNAP.read_text())
        return d["variants"], d["plan"]
    wb = load_workbook(OUT)
    ws = wb["Pricing"]
    plan = wb["SKU plan"]
    sku = {r: plan.cell(row=r, column=3).value for r in range(2, plan.max_row + 1)}
    rows = []
    for r in ws.iter_rows(min_row=2, max_row=62, values_only=True):
        if not r[0]:
            continue
        s = r[5]
        if isinstance(s, str) and s.startswith("='SKU plan'!C"):
            s = sku[int(s.split("C")[-1])]
        rows.append({"handle": r[0], "product": r[1], "status": r[2], "variant": r[3], "vid": str(r[4]), "sku": s, "action": r[15]})
    plan_rows = [[c.value for c in row] for row in plan.iter_rows(min_row=1, max_row=plan.max_row)]
    SNAP.parent.mkdir(parents=True, exist_ok=True)
    SNAP.write_text(json.dumps({"source": "docs/PRICING.xlsx of 12 Dec 2026 (Shopify Admin API read)", "variants": rows, "plan": plan_rows},
                               ensure_ascii=False, indent=1))
    return rows, plan_rows


def build():
    variants, plan_rows = read_old()
    wb = Workbook()

    # ---------------- Read me
    ws = wb.active
    ws.title = "Read me"
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 120
    ws["A1"] = "GAILC Pet: landed-cost pricing, subscriptions and systems"
    ws["A1"].font = TITLE
    lines = [
        ("Status", "DRAFT for Zed. No price is set in Shopify (gate 2). Every variant is $0.00 today. Built 13 Dec 2026 by scripts/build_pricing.py."),
        ("Zed's formula", "Price = product cost + shipping + CPA + card processing + other fees (Shopify, apps, fixed costs) + profit. Profit ≥ 30% of price. Product + shipping ≤ 25% of price (may flex for expensive products). All in USD."),
        ("Shipping", "Shipping ¥ = (rate × kg) + ¥20 per parcel. Rate ¥85/kg for general goods and liquids, ¥90/kg for battery goods (the powered mist gun), from the 可蒙-睿明 logistics sheet of 15 Nov 2026. The line takes parcels up to 2 kg. A 0.05 kg packing allowance is added."),
        ("How a price is built", "'Price build' column Q: (landed cost + CPA + card fixed fee + fixed costs per order) ÷ (1 − card % − refunds % − 30% profit). Column S: landed cost ÷ the cap (25%, or the flexed cap from $60 up). Column T: the higher of the two, Zed's full rule. Column W: the recommended launch price: the 30%-profit price (or the market low, if higher), charm-rounded."),
        ("What the numbers say", "1) China-direct air parcel shipping is $5 to $23 a parcel. For most single items, cost + shipping alone is close to or above the US shelf price, so no single item meets the 25% rule at a market price. 2) The 30% profit rule can be met on every item, but single items then sit 1.1× to 4× above mass retail. 3) Against premium direct brands (PetLab Co., BARK Bright, PrettyLitter), subscriptions and systems are competitive: one CPA is spread over several deliveries, or several items share one parcel and one CPA."),
        ("Recommendation", "Lead every ad with a system (sheet 'Systems') or a subscription (sheet 'Subscriptions'), never a single low-ticket item. Keep single items for repeat buyers and add-ons. To meet the 25% rule at mass-market prices, landed cost has to fall: US stock by sea freight, or a lower brand-owner cost from the supplier. Both are inputs here: change the rate or cost and every price updates."),
        ("Subscriptions", "Sub price = the higher of (a) (landed + card fixed + fixed costs + CPA spread over the expected deliveries) ÷ the same divisor, so the plan earns at least 30% over its life, and (b) the price at which the first box, carrying the full CPA, breaks even. Column L is never below $0."),
        ("Colour code", "Blue text = typed input (edit these). Black = formula. Green = pulled from another sheet. Yellow fill = waiting for Zed or the supplier. Verdict fills: green competitive, amber premium, red not viable as a single item."),
        ("What to edit", "Only blue cells: 'Assumptions' column B, 'Price build' columns F to J and U to V, 'Subscriptions' column E. Everything else recalculates."),
        ("Sources", "Supplier costs: 1688 listing prices (one unit, ¥) read 12 Dec 2026 through Zed's connected Apify account; the listing ID is in column D. Market prices: retailer pages found by web search on 12 and 13 Dec 2026 (Chewy, Walmart, Target, PetSmart, brand sites); see each row. FX: ECB 11 Dec 2026."),
        ("Open questions", "[CONFIRM] US duties: is the ¥85/kg line delivered duty paid? (US de minimis ended Aug 2025.) [CONFIRM] real CPA. [CONFIRM] packed weights. [CONFIRM] costs for the oral spray, finger wipes and the three treats. [CONFIRM] whether the aerosol bath spray can fly. These are in docs/LAUNCH_TODO.md."),
        ("", ""),
        ("EXAMPLE (how one row reads)", "Toothpaste + brush set: ¥86.45 ÷ 6.6806 = $12.94 cost. Shipping (0.17 + 0.05 kg) × ¥85 + ¥20 = ¥38.70 = $5.79. Landed $18.73. 30%-profit price = ($18.73 + $20 CPA + $0.30 + $0.80) ÷ 0.641 = $62.14, so the launch price is $62.99, against a $15 to $30 market. As a single item it does not compete; inside the Fresh Breath System it does."),
    ]
    for i, (k, v) in enumerate(lines, 3):
        ws.cell(row=i, column=1, value=k).font = BOLD
        c = ws.cell(row=i, column=2, value=v)
        c.font, c.alignment = BLACK, WRAP
        ws.row_dimensions[i].height = max(18, 15 * (len(v) // 110 + 1))

    # ---------------- Assumptions
    wa = wb.create_sheet(A)
    wa["A1"] = "Assumptions (blue = edit me)"
    wa["A1"].font = TITLE
    for c, (lab, w) in enumerate(zip(["Input", "Value", "Source / note"], [52, 14, 110]), 1):
        cell = wa.cell(row=3, column=c, value=lab)
        cell.font, cell.fill = HEAD, INK
        wa.column_dimensions[get_column_letter(c)].width = w
    for i, (lab, val, fmt, note) in enumerate(ASSUMPTIONS):
        r = 4 + i
        wa.cell(row=r, column=1, value=lab).font = BLACK
        v = wa.cell(row=r, column=2, value=val)
        v.font = BLACK if isinstance(val, str) and val.startswith("=") else BLUE
        v.number_format = fmt
        if "[CONFIRM" in note:
            v.fill = YELLOW
        n = wa.cell(row=r, column=3, value=note)
        n.font, n.alignment = BLACK, WRAP

    # ---------------- Price build
    wp = wb.create_sheet("Price build")
    labels = ["ID", "Product (page)", "Sell unit", "1688 listing", "Supplier SKU (as listed)", "Supplier cost (¥)", "Packed weight (kg)",
              "Battery? (Y/N)", "Role", "Same parcel as main order? (Y/N)", "Cost ($)", "Billable kg", "Shipping (¥)", "Shipping ($)",
              "Landed cost ($)", "CPA ($)", "30%-profit price ($)", "Landed cap used", "25%-rule price ($)", "Zed's full-rule price ($)",
              "Market low ($)", "Market high, premium ($)", "Launch price ($)", "Profit at launch ($)", "Profit %", "Landed share",
              "vs premium high", "Verdict", "Market source", "Notes"]
    widths = [6, 30, 40, 13, 34, 11, 10, 8, 10, 10, 10, 9, 10, 10, 10, 9, 11, 9, 11, 11, 10, 11, 11, 10, 8, 9, 9, 34, 60, 60]
    head(wp, 4, labels, widths)
    wp["A1"] = "Price build: one row per sell unit"
    wp["A1"].font = TITLE
    wp["A2"] = "Blue = input. Rows with no supplier cost stay blank until it arrives. Formulas: see 'Read me'."
    wp["A2"].font = BLACK
    first = 5
    for i, u in enumerate(U):
        r = first + i
        (uid, prod, unit, lst, sku, cny, kg, bat, role, same, lo, hi, mnote, note) = u
        put(wp, r, 1, uid, BOLD)
        put(wp, r, 2, prod, wrap=True)
        put(wp, r, 3, unit, wrap=True)
        put(wp, r, 4, lst, BLUE)
        put(wp, r, 5, sku, BLUE, wrap=True)
        put(wp, r, 6, cny, BLUE, CNY, None if cny is not None else YELLOW)
        put(wp, r, 7, kg, BLUE, KG, YELLOW if "[CONFIRM" in note and "weight" in note else None)
        put(wp, r, 8, bat, BLUE)
        put(wp, r, 9, role, BLUE)
        put(wp, r, 10, same, BLUE)
        g = f'IF($F{r}="","",'
        put(wp, r, 11, f"={g}F{r}/{FX})", fmt=USD)
        put(wp, r, 12, f"=G{r}+{ALLOW}", fmt=KG)
        put(wp, r, 13, f'=L{r}*IF(H{r}="Y",{BAT},{GEN})+IF(J{r}="Y",0,{FEE})', fmt=CNY)
        put(wp, r, 14, f"=M{r}/{FX}", fmt=USD)
        put(wp, r, 15, f"={g}K{r}+N{r})", fmt=USD)
        put(wp, r, 16, f'=IF(I{r}="add-on",{CPA_ADD},{CPA_NEW})', fmt=USD)
        put(wp, r, 17, f"={g}(O{r}+P{r}+{PFIX}+{FIXED})/{DIV})", fmt=USD)
        put(wp, r, 18, f"={g}IF(Q{r}>={CAPAT},{CAPFLEX},{CAP}))", fmt=PCT)
        put(wp, r, 19, f"={g}O{r}/R{r})", fmt=USD)
        put(wp, r, 20, f"={g}MAX(Q{r},S{r}))", fmt=USD)
        put(wp, r, 21, lo, BLUE, USD)
        put(wp, r, 22, hi, BLUE, USD)
        x = f"MAX(Q{r},U{r})"
        put(wp, r, 23, f"={g}{charm(x)})", fmt=USD)
        put(wp, r, 24, f"={g}W{r}*(1-{PROC}-{REF})-{PFIX}-{FIXED}-O{r}-P{r})", fmt=USD)
        put(wp, r, 25, f"={g}X{r}/W{r})", fmt=PCT)
        put(wp, r, 26, f"={g}O{r}/W{r})", fmt=PCT)
        put(wp, r, 27, f"={g}W{r}/V{r}-1)", fmt=PCT)
        verdict = (f'=IF($F{r}="","Waiting for supplier cost",IF(L{r}>{MAXKG},"Over 2 kg: cannot ship on this line",'
                   f'IF(I{r}="add-on","Add-on only: sell inside an order",IF(W{r}<=V{r},"Competitive",'
                   f'IF(W{r}<=V{r}*1.35,"Premium: needs the value stack","Above market alone: lead with a system or subscription")))))')
        put(wp, r, 28, verdict, wrap=True)
        put(wp, r, 29, mnote, wrap=True)
        put(wp, r, 30, note, wrap=True, fill=YELLOW if "[CONFIRM" in note else None)
    last = first + len(U) - 1
    rng = f"AB{first}:AB{last}"
    wp.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT(AB{first},11)="Competitive"'], fill=OK))
    wp.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT(AB{first},7)="Premium"'], fill=AMBER))
    wp.conditional_formatting.add(rng, FormulaRule(formula=[f'OR(LEFT(AB{first},5)="Above",LEFT(AB{first},4)="Over")'], fill=RED))
    wp.conditional_formatting.add(f"Z{first}:Z{last}", FormulaRule(formula=[f'AND(Z{first}<>"",Z{first}>{CAP})'], font=Font(name=F, color="C00000")))
    s = last + 2
    put(wp, s, 2, "Summary", BOLD)
    put(wp, s + 1, 2, "Sell units with a supplier cost")
    put(wp, s + 1, 3, f'=COUNT(F{first}:F{last})')
    put(wp, s + 2, 2, "Lowest profit % at launch price (must be ≥ 30%)")
    put(wp, s + 2, 3, f'=MIN(Y{first}:Y{last})', fmt=PCT)
    put(wp, s + 3, 2, "Units that meet the 25% landed rule at launch price")
    put(wp, s + 3, 3, f'=COUNTIFS(Z{first}:Z{last},"<="&{CAP})')
    put(wp, s + 4, 2, "Units competitive alone (at or under the premium high)")
    put(wp, s + 4, 3, f'=COUNTIF(AB{first}:AB{last},"Competitive")')
    put(wp, s + 5, 2, "Rule check")
    put(wp, s + 5, 3, f'=IF(C{s+2}>={PROFIT}-0.0005,"Every priced unit clears 30% profit","A unit is under 30%: check column Y")')
    PB_RANGE = (first, last)

    def look(col, key):
        return f"INDEX({PB}!${col}${first}:${col}${last},MATCH({key},{PB}!$A${first}:$A${last},0))"

    # ---------------- Subscriptions
    wsb = wb.create_sheet("Subscriptions")
    wsb["A1"] = "Subscriptions: one plan per consumable"
    wsb["A1"].font = TITLE
    wsb["A2"] = "The first-order CPA is spread over the expected deliveries (Assumptions B25). Column L must stay ≥ $0 and column N ≥ 30%."
    labels = ["Plan", "Product", "Ships each time", "Sell unit", "Every (weeks)", "Landed cost ($)", "One-time launch price ($)",
              "CPA per delivery, spread ($)", "Subscription floor ($): the higher of 30% over the plan and a break-even first box", "Subscription price ($)", "Saving vs one-time", "First-box profit ($)",
              "Renewal profit ($)", "Profit over the plan", "Landed share", "Cost to buyer per month ($)", "Premium market comparison", "First-box bonus (proposal)", "Verdict"]
    widths = [12, 26, 30, 8, 9, 10, 11, 11, 11, 11, 10, 11, 11, 10, 9, 11, 46, 40, 34]
    head(wsb, 4, labels, widths)
    for i, (pid, prod, ships, bid, weeks, mkt, bonus) in enumerate(SUBS):
        r = 5 + i
        put(wsb, r, 1, pid, BOLD)
        put(wsb, r, 2, prod, wrap=True)
        put(wsb, r, 3, ships, wrap=True)
        put(wsb, r, 4, bid, GREEN)
        put(wsb, r, 5, weeks, BLUE, "0", YELLOW)
        put(wsb, r, 6, f'={look("O", f"D{r}")}', GREEN, USD)
        put(wsb, r, 7, f'={look("W", f"D{r}")}', GREEN, USD)
        put(wsb, r, 8, f"=({CPA_NEW}+({NDEL}-1)*{CPA_REN})/{NDEL}", fmt=USD)
        put(wsb, r, 9, f'=IF(F{r}="","",MAX((F{r}+{PFIX}+{FIXED}+H{r})/{DIV},(F{r}+{PFIX}+{FIXED}+{CPA_NEW})/(1-{PROC}-{REF})))', fmt=USD)
        put(wsb, r, 10, f'=IF(F{r}="","",{charm(f"I{r}")})', fmt=USD)
        put(wsb, r, 11, f'=IF(F{r}="","",1-J{r}/G{r})', fmt=PCT)
        put(wsb, r, 12, f'=IF(F{r}="","",J{r}*(1-{PROC}-{REF})-{PFIX}-{FIXED}-F{r}-{CPA_NEW})', fmt=USD)
        put(wsb, r, 13, f'=IF(F{r}="","",J{r}*(1-{PROC}-{REF})-{PFIX}-{FIXED}-F{r}-{CPA_REN})', fmt=USD)
        put(wsb, r, 14, f'=IF(F{r}="","",(L{r}+({NDEL}-1)*M{r})/({NDEL}*J{r}))', fmt=PCT)
        put(wsb, r, 15, f'=IF(F{r}="","",F{r}/J{r})', fmt=PCT)
        put(wsb, r, 16, f'=IF(F{r}="","",J{r}/(E{r}*7/30.44))', fmt=USD)
        put(wsb, r, 17, mkt, wrap=True)
        put(wsb, r, 18, bonus, wrap=True, fill=YELLOW if "[CONFIRM" in bonus else None)
        put(wsb, r, 19, f'=IF(F{r}="","Waiting for supplier cost",IF(N{r}<{PROFIT}-0.0005,"Under 30%: raise the price",IF(L{r}<0,"First box loses money: raise the price","Passes: 30% over the plan, first box ≥ $0")))', wrap=True)
    sl = 5 + len(SUBS) - 1
    wsb.conditional_formatting.add(f"S5:S{sl}", FormulaRule(formula=['LEFT(S5,6)="Passes"'], fill=OK))
    wsb.conditional_formatting.add(f"S5:S{sl}", FormulaRule(formula=['LEFT(S5,6)<>"Passes"'], fill=RED))

    # ---------------- Systems
    wsy = wb.create_sheet("Systems")
    wsy["A1"] = "Systems: several items, one parcel, one CPA"
    wsy["A1"].font = TITLE
    wsy["A2"] = "Every component ships from the main GAILC 1688 shop, so one parcel fee applies. Component prices are the single launch prices from 'Price build'."
    labels = ["System", "Name", "Leads on", "What is inside", "Components", "Supplier cost (¥)", "Packed weight (kg)", "Battery inside?",
              "Shipping (¥)", "Landed cost ($)", "30%-profit price ($)", "System price ($)", "Same items bought one by one ($)", "Saving vs one by one",
              "Profit ($)", "Profit %", "Landed share", "Verdict"]
    widths = [8, 28, 22, 46, 12, 11, 10, 9, 10, 10, 11, 11, 12, 10, 10, 9, 9, 34]
    head(wsy, 4, labels, widths)
    for i, (sid, name, leads, inside, comps) in enumerate(SYSTEMS):
        r = 5 + i
        put(wsy, r, 1, sid, BOLD)
        put(wsy, r, 2, name, wrap=True)
        put(wsy, r, 3, leads, wrap=True)
        put(wsy, r, 4, inside, wrap=True)
        put(wsy, r, 5, ", ".join(comps), GREEN)
        put(wsy, r, 6, "=" + "+".join(look("F", f'"{c}"') for c in comps), GREEN, CNY)
        put(wsy, r, 7, "=" + "+".join(look("G", f'"{c}"') for c in comps), GREEN, KG)
        put(wsy, r, 8, "=IF(OR(" + ",".join(f'{look("H", chr(34) + c + chr(34))}="Y"' for c in comps) + '),"Y","N")', GREEN)
        put(wsy, r, 9, f'=(G{r}+{ALLOW})*IF(H{r}="Y",{BAT},{GEN})+{FEE}', fmt=CNY)
        put(wsy, r, 10, f"=(F{r}+I{r})/{FX}", fmt=USD)
        put(wsy, r, 11, f"=(J{r}+{CPA_NEW}+{PFIX}+{FIXED})/{DIV}", fmt=USD)
        put(wsy, r, 12, f"={charm(f'K{r}')}", fmt=USD)
        put(wsy, r, 13, "=" + "+".join(look("W", f'"{c}"') for c in comps), GREEN, USD)
        put(wsy, r, 14, f"=1-L{r}/M{r}", fmt=PCT)
        put(wsy, r, 15, f"=L{r}*(1-{PROC}-{REF})-{PFIX}-{FIXED}-J{r}-{CPA_NEW}", fmt=USD)
        put(wsy, r, 16, f"=O{r}/L{r}", fmt=PCT)
        put(wsy, r, 17, f"=J{r}/L{r}", fmt=PCT)
        put(wsy, r, 18, f'=IF(G{r}+{ALLOW}>{MAXKG},"Over 2 kg: split the parcel",IF(P{r}<{PROFIT}-0.0005,"Under 30%","Passes 30%; one parcel"))', wrap=True)

    # ---------------- Shopify variants
    wv = wb.create_sheet("Shopify variants")
    wv["A1"] = "Shopify variants → recommended prices (nothing is set until Zed approves gate 2)"
    wv["A1"].font = TITLE
    labels = ["Product handle", "Product", "Status", "Variant", "Variant ID", "SKU", "Sell unit", "Launch price ($)", "Subscription price ($)",
              "Profit at launch", "Verdict", "Current Shopify price ($)", "Action (from the SKU plan)", "Pricing note"]
    widths = [34, 30, 9, 30, 17, 32, 9, 11, 12, 10, 34, 11, 46, 46]
    head(wv, 3, labels, widths)
    sub_by_unit = {s[3]: 5 + i for i, s in enumerate(SUBS)}
    for i, v in enumerate(variants):
        r = 4 + i
        key = (v["handle"], v["variant"])
        uid, pnote = VARIANT_MAP.get(key, (None, ""))
        skip = str(v["action"]).startswith(("REMOVE", "MERGE"))
        fill = RED if skip else None
        for c, val in enumerate([v["handle"], v["product"], v["status"], v["variant"], v["vid"], v["sku"]], 1):
            put(wv, r, c, val, fill=fill)
        if uid and not skip:
            put(wv, r, 7, uid, GREEN)
            put(wv, r, 8, f'={look("W", f"G{r}")}', GREEN, USD)
            sr = sub_by_unit.get(uid)
            put(wv, r, 9, f"=Subscriptions!J{sr}" if sr else "", GREEN, USD)
            put(wv, r, 10, f'={look("Y", f"G{r}")}', GREEN, PCT)
            put(wv, r, 11, f'={look("AB", f"G{r}")}', GREEN, wrap=True)
        else:
            for c in range(7, 12):
                put(wv, r, c, "" if c != 11 else "No price: row is slated for removal or merge (gate 3)", fill=fill, wrap=True)
        put(wv, r, 12, 0, BLUE, USD, fill)
        put(wv, r, 13, v["action"], wrap=True, fill=fill)
        put(wv, r, 14, pnote, wrap=True, fill=YELLOW if "[CONFIRM" in pnote else fill)

    # ---------------- SKU plan (carried over unchanged, values)
    wk = wb.create_sheet("SKU plan")
    for ri, row in enumerate(plan_rows, 1):
        for ci, val in enumerate(row, 1):
            c = wk.cell(row=ri, column=ci, value=val)
            c.font = HEAD if ri == 1 else (BLUE if ci in (8, 9, 10) else BLACK)
            if ri == 1:
                c.fill = INK
            elif ci in (8, 9, 10) and val in (None, ""):
                c.fill = YELLOW
    for ci, w in enumerate([34, 30, 32, 9, 14, 12, 8, 10, 10, 14, 10, 30, 10, 50, 46], 1):
        wk.column_dimensions[get_column_letter(ci)].width = w
    wk.freeze_panes = "C2"

    for sh in wb.worksheets:
        sh.sheet_view.showGridLines = False
        for row in sh.iter_rows():
            for c in row:
                if c.font and c.font.name != F:
                    c.font = Font(name=F, bold=c.font.bold, color=c.font.color, size=c.font.size)
    wb.save(OUT)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(U)} sell units, {len(SUBS)} plans, {len(SYSTEMS)} systems, {len(variants)} variants")


if __name__ == "__main__":
    build()
