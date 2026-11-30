import pandas as pd

PATH = "电商练习数据.xlsx"

# ============ 1. 读入：全部按字符串读，保前导零 / 保长数字精度 ============
d = pd.read_excel(PATH, sheet_name="订单原始数据_脏", dtype=str)

# ============ 2. 去全空行（只删整行都为空的） ============
d = d.dropna(how="all")
print(f"去全空行后：{d.shape}")  # (121, 9)

# 文本列先做 strip（后面每步都用得上，且不改变内容语义）
for col in ["订单编号", "用户编号", "用户姓名", "手机号", "商品信息", "订单状态"]:
    d[col] = d[col].str.strip()  # NaN 保持 NaN，不会被变成 "nan"

# ============ 3. 金额：去空格、去符号，再转数值 ============
d["order_amount"] = pd.to_numeric(
    d["订单金额"].str.replace(r"[¥￥元\s,]", "", regex=True), errors="coerce"
)
print("金额处理失败行数：", d["order_amount"].isna().sum())  # 0

# ============ 4. 日期：三种格式统一后转 datetime ============
# 2026-03-05 14:20 / 2026/03/05 / 2026年03月05日  →  2026-03-05[ 14:20]
s = (
    d["下单时间"]
    .str.replace("年", "-", regex=False)
    .str.replace("月", "-", regex=False)
    .str.replace("日", "", regex=False)
    .str.replace("/", "-", regex=False)
)
d["order_time"] = pd.to_datetime(s, errors="coerce")
print("日期解析失败行数：", d["order_time"].isna().sum())  # 0

# ============ 5. 商品信息：先切第一个 - 取编号，再从右边切最后一个 - 取品类 ============
parts = d["商品信息"].str.split("-", n=1, expand=True)
d["product_id"] = parts[0].str.strip().str.upper()
rest = parts[1].str.strip()  # "Type-C 数据线-数码配件"
d["product_name"] = rest.str.rsplit("-", n=1).str[0].str.strip()
d["category"] = rest.str.rsplit("-", n=1).str[1].str.strip()

d["quantity"] = pd.to_numeric(d["数量"], errors="coerce").astype("Int64")

# ============ 6. 用户编号 / 姓名：strip + 统一大小写 ============
d["用户编号"] = d["用户编号"].str.upper()
d["用户姓名"] = d["用户姓名"].str.strip()
d["手机号"] = d["手机号"].str.strip()

# ============ 7. 状态：中文与数字映射成同一口径 ============
status_map = {"1": 1, "已支付": 1, "2": 2, "已取消": 2, "3": 3, "已完成": 3}
d["order_status"] = pd.to_numeric(
    d["订单状态"].map(status_map), errors="coerce"
).astype("Int64")
print("状态未映射行数：", d["order_status"].isna().sum())  # 0

# ============ 8. 按订单号去重，保留首条 ============
print("去重前：", len(d), " 重复单号：", d["订单编号"].duplicated().sum())  # 121 / 3
d["订单编号"] = d["订单编号"].str.upper()
d = d.drop_duplicates(subset="订单编号", keep="first")
print("去重后：", d.shape)  # (118, 17)

clean = d[
    [
        "订单编号",
        "用户编号",
        "用户姓名",
        "手机号",
        "product_id",
        "product_name",
        "category",
        "quantity",
        "order_amount",
        "order_time",
        "order_status",
    ]
].copy()
clean = clean.rename(columns={"订单编号": "order_id", "用户编号": "user_id"})

# 那 1 行商品信息缺失的单独标出来，不删（删了行数就对不上）
clean["product_id"] = clean["product_id"].where(clean["product_name"].notna())
print("商品信息缺失行：")
print(clean[clean["product_name"].isna()][["order_id", "order_amount"]])

# ============ 9. 对账：跟 order_info 的同批订单比 ============
o = pd.read_excel(PATH, sheet_name="order_info")
sub = o[o["order_id"].isin(clean["order_id"])]

print("\n===== 对账结果 =====")
print(f"行数      清洗 {len(clean)}  /  order_info 子集 {len(sub)}")

diff_a = set(clean["order_id"]) - set(sub["order_id"])
diff_b = set(sub["order_id"]) - set(clean["order_id"])
print(f"订单号差集 清洗多了 {len(diff_a)} 条 / 原表多了 {len(diff_b)} 条")
if diff_a:
    print("  多出：", sorted(diff_a))
if diff_b:
    print("  缺少：", sorted(diff_b))

amt_clean = round(clean["order_amount"].sum(), 2)
amt_sub = round(sub["order_amount"].sum(), 2)
print(
    f"金额合计  清洗 {amt_clean:,.2f}  /  原表 {amt_sub:,.2f}  /  差 {amt_clean - amt_sub:,.2f}"
)

print(
    f"日期范围  清洗 {clean['order_time'].min().date()} ~ {clean['order_time'].max().date()}"
)
print(
    f"         原表 {sub['order_time'].min().date()} ~ {sub['order_time'].max().date()}"
)

# 逐单金额是否一致（比总和更严格）
one2one = (
    clean.set_index("order_id")["order_amount"]
    - sub.set_index("order_id")["order_amount"]
).abs()
print(f"逐单金额不一致：{(one2one > 0.01).sum()} 行")
