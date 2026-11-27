import random
import pandas as pd
import streamlit as st

st.set_page_config(page_title="居服員薪資計算與薪資單系統", layout="wide")

st.title("🏥 居家長照機構｜居服員薪資計算與薪資單系統")

caregivers = [
    {"id": "CG001", "name": "林美惠"},
    {"id": "CG002", "name": "陳淑芬"},
    {"id": "CG003", "name": "張雅玲"},
    {"id": "CG004", "name": "黃秀英"},
    {"id": "CG005", "name": "王麗華"},
    {"id": "CG006", "name": "李佩珊"},
]
clients = [
    "王阿嬤 (中壢區)",
    "李爺爺 (平鎮區)",
    "陳奶奶 (八德區)",
    "林老先生 (桃園區)",
    "黃阿公 (楊梅區)",
    "周婆婆 (蘆竹區)",
]
ba_items = [
    "BA01+BA07 身體清潔與進食",
    "BA04 協助沐浴及洗頭",
    "BA05 餐食照顧",
    "BA13+BA14 陪同外出就醫",
    "BA15 家務協助",
]
dates = [
    ("2026-11-02", False),
    ("2026-11-03", False),
    ("2026-11-04", False),
    ("2026-11-05", False),
    ("2026-11-06", False),
    ("2026-11-07", True),
    ("2026-11-09", False),
    ("2026-11-10", False),
    ("2026-11-11", False),
    ("2026-11-12", False),
    ("2026-11-14", True),
    ("2026-11-16", False),
    ("2026-11-18", False),
    ("2026-11-20", False),
]


def generate_data():
  rows = []
  for i in range(1, 61):
    cg = random.choice(caregivers)
    dt, is_weekend = random.choice(dates)
    rows.append({
        "單號": f"HC{i:03d}",
        "日期": dt,
        "時段類型": "假日" if is_weekend else "平日",
        "員工編號": cg["id"],
        "居服員": cg["name"],
        "個案": random.choice(clients),
        "服務項目": random.choice(ba_items),
        "實際時數": random.choice([1.0, 1.5, 2.0]),
    })
  return pd.DataFrame(rows).sort_values("日期").reset_index(drop=True)


if "df_records" not in st.session_state:
  st.session_state.df_records = generate_data()

if st.button("🎲 隨機產生 60 筆打卡紀錄"):
  st.session_state.df_records = generate_data()

st.subheader("⚙️ 1. 薪資計算參數設定")
c1, c2, c3, c4, c5, c6 = st.columns(6)
rate_hourly = c1.number_input("平日基本時薪 (元)", value=240, step=10)
rate_transit = c2.number_input("轉場交通時薪 (元)", value=200, step=10)
transit_per_case = c3.number_input(
    "每案轉場時數 (hr)", value=0.25, step=0.05
)
weekend_mult = c4.number_input("假日加班倍率", value=1.34, step=0.01)
allowance = c5.number_input("油資通訊補貼 (元)", value=800, step=100)
insurance = c6.number_input("勞健保自付額 (元)", value=1584, step=50)

df = st.session_state.df_records
summary_list = []

for cg in caregivers:
  emp_df = df[df["員工編號"] == cg["id"]]
  cases = len(emp_df)
  weekday_hrs = emp_df[emp_df["時段類型"] == "平日"]["實際時數"].sum()
  weekend_hrs = emp_df[emp_df["時段類型"] == "假日"]["實際時數"].sum()
  total_hrs = weekday_hrs + weekend_hrs
  transit_hrs = round(cases * transit_per_case, 2)

  base_pay = round(weekday_hrs * rate_hourly)
  transit_pay = round(transit_hrs * rate_transit)
  weekend_pay = round(weekend_hrs * rate_hourly * weekend_mult)
  emp_allowance = allowance if cases > 0 else 0
  gross_pay = base_pay + transit_pay + weekend_pay + emp_allowance
  deduction = insurance if cases > 0 else 0
  net_pay = gross_pay - deduction

  summary_list.append({
      "員工編號": cg["id"],
      "姓名": cg["name"],
      "服務案次": cases,
      "平日時數": weekday_hrs,
      "假日時數": weekend_hrs,
      "總時數": total_hrs,
      "轉場時數": transit_hrs,
      "基本薪資": base_pay,
      "轉場工資": transit_pay,
      "假日加班費": weekend_pay,
      "補貼": emp_allowance,
      "應發總額": gross_pay,
      "應扣總額": deduction,
      "實領薪資": net_pay,
  })

df_summary = (
    pd.DataFrame(summary_list)
    .sort_values("實領薪資", ascending=False)
    .reset_index(drop=True)
)

col_left, col_right = st.columns([1.2, 1])

with col_left:
  st.subheader("📊 2. 全員薪資彙整總表")
  st.dataframe(
      df_summary[[
          "員工編號",
          "姓名",
          "服務案次",
          "總時數",
          "應發總額",
          "應扣總額",
          "實領薪資",
      ]],
      use_container_width=True,
      hide_index=True,
  )

  st.subheader("📋 3. 隨機帶入之打卡紀錄明細")
  st.dataframe(df, use_container_width=True, hide_index=True)

with col_right:
  st.subheader("🧾 4. 個人薪資明細單")
  selected_name = st.selectbox(
      "選擇居服員檢視薪資單",
      df_summary["員工編號"] + " - " + df_summary["姓名"],
  )
  sel_id = selected_name.split(" - ")[0]
  emp = df_summary[df_summary["員工編號"] == sel_id].iloc[0]

  st.markdown(f"""
    ### ○○居家長照機構 薪資明細單
    - **員工編號**：{emp['員工編號']} ｜ **姓名**：{emp['姓名']}
    - **計薪週期**：2026 年 11 月份 ｜ **總服務案次**：{emp['服務案次']} 案（總時數 {emp['總時數']} hr）
    """)

  payslip_table = pd.DataFrame({
      "應發項目 (A)": [
          f"基本服務薪資 ({emp['平日時數']} hr)",
          f"轉場交通工資 ({emp['轉場時數']} hr)",
          f"假日出勤加班費 ({emp['假日時數']} hr)",
          "油資與通訊定額補貼",
          "**應發總金額 (A)**",
      ],
      "應發金額": [
          f"${emp['基本薪資']:,}",
          f"${emp['轉場工資']:,}",
          f"${emp['假日加班費']:,}",
          f"${emp['補貼']:,}",
          f"**${emp['應發總額']:,}**",
      ],
      "應扣項目 (B)": [
          "勞健保自付額合計",
          "請假 / 其他扣款",
          "",
          "",
          "**應扣總金額 (B)**",
      ],
      "應扣金額": [f"${emp['應扣總額']:,}", "$0", "", "", f"**${emp['應扣總額']:,}**"],
  })
  st.table(payslip_table)
  st.success(f"💰 本月實領薪資總額 (A - B)：NT$ {emp['實領薪資']:,}")
