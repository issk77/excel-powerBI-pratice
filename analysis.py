import pandas as pd

PATH = "电商练习数据.xlsx"

users = pd.read_excel(PATH, sheet_name="users")
products = pd.read_excel(PATH, sheet_name="products")
orders = pd.read_excel(PATH, sheet_name="order_info")


def build_detail(df, user_key, prod_key):
    """orders → 明细宽表；行数必须不变"""
    n0 = len(df)
    out = df.merge(
        users[["user_id", "user_name", "city", "member_level"]],
        on="user_id",
        how="left",
        validate="many_to_one",
    ).merge(
        products[["product_id", "product_name", "category", "brand", "price"]],
        on="product_id",
        how="left",
        suffixes=("", "_标准"),
        validate="many_to_one",
    )
    assert len(out) == n0, f"行数膨胀了！{n0} → {len(out)}"
    return out


detail = build_detail(orders, "user_id", "product_id")

# 匹配体检
print("行数:", len(orders), "→", len(detail))
print("用户未匹配:", detail["city"].isna().sum())
print("商品未匹配:", detail["category"].isna().sum())
# 有未匹配时，把具体订单打出来
print(detail[detail["category"].isna()][["order_id", "product_id"]])

# 有效订单口径：1 已支付 / 3 已完成
valid = detail[detail["order_status"].isin([1, 3])]
print("有效单:", len(valid), " GMV:", round(valid["order_amount"].sum(), 2))

# ---- 一组：品类 GMV ----
cat = (
    valid.groupby("category")
    .agg(GMV=("order_amount", "sum"), 订单数=("order_id", "count"))
    .round(2)
    .sort_values("GMV", ascending=False)
)
print(cat)

# 对基准
bench = {
    "手机": 31343.30,
    "数码配件": 18209.10,
    "食品": 13892.50,
    "服饰": 8646.40,
    "家居用品": 3382.20,
}
for k, v in bench.items():
    got = cat["GMV"].get(k, 0)
    print(f"{k:<4} 计算 {got:>10,.2f}  基准 {v:>10,.2f}  差 {got - v:>6.2f}")

# ---- 二组：城市 GMV ----
city = (
    valid.groupby("city")
    .agg(
        GMV=("order_amount", "sum"),
        订单数=("order_id", "count"),
        下单用户数=("user_id", "nunique"),
    )
    .round(2)
    .sort_values("GMV", ascending=False)
)
print(city)

# ---- 三组：会员等级 ----
level = (
    valid.groupby("member_level")
    .agg(
        GMV=("order_amount", "sum"),
        订单数=("order_id", "count"),
        下单用户数=("user_id", "nunique"),
    )
    .round(2)
    .sort_values("GMV", ascending=False)
)
print(level)

# ---- 四组：月度 GMV + 订单数 ----
month = (
    valid.assign(月份=valid["order_time"].dt.to_period("M"))
    .groupby("月份")
    .agg(GMV=("order_amount", "sum"), 订单数=("order_id", "count"))
    .round(2)
)
print(month)
