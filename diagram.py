import matplotlib.pyplot as plt
import pandas as pd

# ---------------------- 1. 全局中文字体配置（必须，否则中文方框） ----------------------
plt.rcParams["font.sans-serif"] = [
    "SimHei"
]  # Windows黑体；Mac请改成 ["Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示方块

PATH = "电商练习数据.xlsx"
users = pd.read_excel(PATH, sheet_name="users")
products = pd.read_excel(PATH, sheet_name="products")
orders = pd.read_excel(PATH, sheet_name="order_info")


# 合并宽表
def build_detail(df):
    n0 = len(df)
    out = df.merge(
        users[["user_id", "user_name", "city", "member_level"]],
        on="user_id",
        how="left",
        validate="many_to_one",
    ).merge(
        products[["product_id", "category", "brand", "price"]],
        on="product_id",
        how="left",
        validate="many_to_one",
    )
    assert len(out) == n0, f"行数膨胀 {n0} → {len(out)}"
    return out


detail = build_detail(orders)
valid = detail[detail["order_status"].isin([1, 3])].copy()  # 有效订单

# 计算分组数据
cat = (
    valid.groupby("category")
    .agg(GMV=("order_amount", "sum"), 订单数=("order_id", "count"))
    .round(2)
)
cat["占比%"] = (cat["GMV"] / cat["GMV"].sum() * 100).round(2)

city = (
    valid.groupby("city")
    .agg(GMV=("order_amount", "sum"))
    .round(2)
    .sort_values("GMV", ascending=False)
)
city_top8 = city.head(8)

month = (
    valid.assign(月份=valid["order_time"].dt.to_period("M"))
    .groupby("月份")
    .agg(GMV=("order_amount", "sum"))
    .round(2)
)
# period转字符串方便绘图x轴显示
month["月份_str"] = month.index.astype(str)


# ---------------------- 2行2列画布，4张图 ----------------------
fig, axes = plt.subplots(nrows=2, ncols=2, figsize=(16, 12), dpi=120)
ax1, ax2 = axes[0]
ax3, ax4 = axes[1]

# ========== 图1：左上 月度GMV折线图 ==========
ax1.plot(month["月份_str"], month["GMV"], marker="o", color="#1f77b4", linewidth=2)
ax1.set_title("月度GMV趋势", fontsize=13)
ax1.set_xlabel("月份")
ax1.set_ylabel("GMV(元)")
ax1.tick_params(axis="x", rotation=45)
ax1.grid(alpha=0.3)

# ========== 图2：右上 品类GMV占比【横向条形，不用饼图】 ==========
cat_sort = cat.sort_values("占比%", ascending=True)
bars = ax2.barh(cat_sort.index, cat_sort["占比%"], color="#2ca02c")
ax2.set_title("各品类GMV占比", fontsize=13)
ax2.set_xlabel("占比(%)")
# 在条形上标注百分比数值
for bar in bars:
    w = bar.get_width()
    ax2.text(
        w + 0.3,
        bar.get_y() + bar.get_height() / 2,
        f"{w:.1f}%",
        va="center",
        fontsize=9,
    )

# ========== 图3：左下 城市GMV Top8 横向条形 ==========
city_sort = city_top8.sort_values("GMV", ascending=True)
bars3 = ax3.barh(city_sort.index, city_sort["GMV"], color="#ff7f0e")
ax3.set_title("城市GMV Top8", fontsize=13)
ax3.set_xlabel("GMV(元)")
for bar in bars3:
    w = bar.get_width()
    ax3.text(
        w + 200,
        bar.get_y() + bar.get_height() / 2,
        f"{w:,.0f}",
        va="center",
        fontsize=8,
    )

# ========== 图4：右下 订单金额分布直方图 ==========
ax4.hist(valid["order_amount"], bins=30, color="#9467bd", alpha=0.75, edgecolor="black")
ax4.set_title("有效订单金额分布直方图", fontsize=13)
ax4.set_xlabel("订单金额(元)")
ax4.set_ylabel("订单条数")
ax4.grid(axis="y", alpha=0.3)


# ---------------------- 保存图片 bbox_inches="tight" 裁剪多余空白，防止标签被切掉 ----------------------
fig.suptitle("电商销售数据分析看板", fontsize=16, y=0.98)
plt.tight_layout()
plt.savefig("电商分析_四张图.png", bbox_inches="tight", dpi=150)
plt.show()
