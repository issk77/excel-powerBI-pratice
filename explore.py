import pandas as pd

file_path = "电商练习数据.xlsx"

all_sheets = pd.read_excel(file_path, sheet_name=None)
target_sheets = ["users", "products", "order_info", "订单原始数据_脏"]

# ==========2.逐表打印 shape、dtypes、head、缺失isna计数，输出字段字典==========
for sheet in target_sheets:
    df = all_sheets[sheet]
    print("="*60)
    print(f"【工作表：{sheet}】") 
    print(f"shape(行,列): {df.shape}")
    print("\n====字段类型 dtypes ====")
    print(df.dtypes)
    print("\n====缺失值统计 isna.sum() ====")
    print(df.isna().sum())
    print("\n====前3行 head(3) ====")
    print(df.head(3))

    # 输出字段字典：{列名:数据类型}
    field_dict = dict(df.dtypes)
    print("\n====字段字典 ====")
    for col, dtype in field_dict.items():
        print(f"{col} : {dtype}")
    print("="*60 + "\n\n")


# ==========3.只拿 order_info 计算指标，校验基准值==========
order_df = all_sheets["order_info"]

# 筛选有效订单 order_status in [1,3]；排除2已取消
valid_condition = order_df["order_status"].isin([1, 3])
valid_df = order_df[valid_condition]

# 计算三个指标
gmv = valid_df["order_amount"].sum()
order_count = valid_df.shape[0]
distinct_user = valid_df["user_id"].nunique()

print("★★有效订单计算结果（校验标准 GMV=75473.50,订单数=207,用户数=36）")
print(f"GMV = {gmv:.2f}")
print(f"有效订单条数 = {order_count}")
print(f"去重下单用户数 = {distinct_user}")

# 判断是否和基准对上
print("\n====校验结果==== ")
bench_gmv = 75473.50
bench_order = 207
bench_user =36

if abs(gmv - bench_gmv) < 0.01 and order_count == bench_order and distinct_user == bench_user:
    print("✅全部校验通过！数值和文档基准一致")
else:
    print("❌数值不匹配，请检查：是否过滤status=2；order_amount是否为数值类型")
