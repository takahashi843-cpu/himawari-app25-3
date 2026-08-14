import streamlit as st
import pandas as pd
import numpy as np

# ページ設定（スマホ表示に最適化するためレスポンス設計）
st.set_page_config(
    page_title="攻めと守りの家計バランスシミュレーター",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# カスタムCSSでスマホ用のスタイリッシュなデザインに調整
st.markdown("""
<style>
    .main {
        background-color: #fcfcfc;
    }
    h1, h2, h3 {
        color: #2F5496 !important;
        font-family: 'Helvetica Neue', Arial, sans-serif;
    }
    .stButton>button {
        background-color: #2F5496;
        color: white;
        border-radius: 8px;
        width: 100%;
        height: 50px;
        font-size: 18px;
        font-weight: bold;
        border: none;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #1F3864;
        transform: translateY(-2px);
    }
    .card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #2F5496;
        margin-bottom: 20px;
    }
    .card-nisa {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #2E7D32;
        margin-bottom: 20px;
    }
    .card-danger {
        background-color: #fff8f8;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #C62828;
        margin-bottom: 20px;
    }
    .highlight {
        font-size: 24px;
        font-weight: bold;
        color: #2F5496;
    }
    .highlight-nisa {
        font-size: 24px;
        font-weight: bold;
        color: #2E7D32;
    }
    .highlight-danger {
        font-size: 24px;
        font-weight: bold;
        color: #C62828;
    }
</style>
""", unsafe_allow_html=True)

# アプリヘッダー
st.title("🛡️ 攻めと守りの家計シミュレーター")
st.markdown("---")
st.markdown("##### 2026年改正保険業法「ロ方式」対応準拠")
st.write("国の保障（遺族年金・傷病手当金）、共働き配偶者収入、将来のお子様の教育資金（最大5名個別設定）、そして「住まいの条件」による住宅ローン免除（団信）まで完全に考慮した家計シミュレーターです。")

# タブ設計
tab1, tab2 = st.tabs(["🛡️ 万が一の引き算（遺族年金）", "🤕 働けなくなった時の引き算（傷病手当）"])

with tab1:
    st.write("### STEP 1：ご家族情報・ご意向の入力")
    
    col1, col2 = st.columns(2)
    with col1:
        age_owner = st.number_input("世帯主の現在の年齢（歳）", min_value=18, max_value=60, value=32, step=1, key="owner_age_t1")
        child_count = st.selectbox("お子様の人数（人）", [1, 2, 3, 4, 5], index=2, key="child_count_t1")
    with col2:
        job_type = st.selectbox("世帯主の働き方", ["会社員・公務員（厚生年金）", "自営業・フリーランス（国民年金のみ）"], key="job_type_t1")
        annual_income = st.slider("現在の世帯主の年収（万円）", min_value=200, max_value=1500, value=500, step=50, key="income_t1")
        
        # 共働き・配偶者収入設定
        partner_job = st.selectbox("配偶者様の働き方", ["専業主婦・主夫（収入なし）", "パート・アルバイト", "会社員・公務員フルタイム", "自営業"], key="partner_job_t1")
        if partner_job == "専業主婦・主夫（収入なし）":
            partner_income = 0
        elif partner_job == "パート・アルバイト":
            partner_income = st.slider("配偶者様の年収（万円）", min_value=50, max_value=150, value=100, step=10, key="partner_income_p")
        else:
            partner_income = st.slider("配偶者様の年収（万円）", min_value=150, max_value=1000, value=300, step=50, key="partner_income_f")

    st.write("---")
    st.write("### STEP 2：【5児個別対応】将来の教育プラン進路シミュレーション")
    st.write("お子様それぞれのご年齢とこれからの進路プランを設定してください。それぞれの現在年齢に基づき、**「これから進学時に発生する将来教育資金のみ」**を1円単位で正確に自動算出します（過去に支払い済みの期間は自動カット）。")
    
    # 子どもごとの個別設定フォーム（expanderでスマホ画面でもスッキリとレイアウト）
    child_ages = []
    child_details_text = []
    total_future_edu_cost = 0

    # 1年間あたりの教育費計算関数
    def get_child_edu_cost(age, kinder_opt, elem_opt, junior_opt, high_opt, univ_opt):
        kinder_annual = 550000 / 3 if "公立" in kinder_opt else 1050000 / 3
        elem_annual = 2000000 / 6 if "公立" in elem_opt else 11000000 / 6
        junior_annual = 1600000 / 3 if "公立" in junior_opt else 4700000 / 3
        high_annual = 1800000 / 3 if "公立" in high_opt else 3100000 / 3
        
        if "国公立" in univ_opt:
            univ_annual = 2500000 / 4
        elif "私立文系" in univ_opt:
            univ_annual = 4100000 / 4
        else:
            univ_annual = 5500000 / 4
            
        cost = 0
        # 幼稚園残り
        if age < 3: cost += (kinder_annual * 3)
        elif age < 6: cost += (kinder_annual * (6 - age))
        # 小学校残り
        if age < 6: cost += (elem_annual * 6)
        elif age < 12: cost += (elem_annual * (12 - age))
        # 中学校残り
        if age < 12: cost += (junior_annual * 3)
        elif age < 15: cost += (junior_annual * (15 - age))
        # 高校残り
        if age < 15: cost += (high_annual * 3)
        elif age < 18: cost += (high_annual * (18 - age))
        # 大学残り
        if age < 18: cost += (univ_annual * 4)
        elif age < 22: cost += (univ_annual * (22 - age))
        return cost

    # 第1子設定
    with st.expander("👧 第1子（長子）の年齢・進路設定", expanded=True):
        col_c1_1, col_c1_2 = st.columns(2)
        with col_c1_1:
            child1_age = st.number_input("第1子の現在の年齢（才）", min_value=0, max_value=22, value=6, step=1, key="c1_age")
            child1_k = st.selectbox("幼稚園（3年間）", ["公立（約55万円）", "私立（約105万円）"], index=0, key="c1_k")
            child1_e = st.selectbox("小学校（6年間）", ["公立（約200万円）", "私立（約1,100万円）"], index=0, key="c1_e")
        with col_c1_2:
            child1_j = st.selectbox("中学校（3年間）", ["公立（約160万円）", "私立（約470万円）"], index=0, key="c1_j")
            child1_h = st.selectbox("高校（3年間）", ["公立（約180万円）", "私立（約310万円）"], index=0, key="c1_h")
            child1_u = st.selectbox("大学（4年間）", ["国公立大学（約250万円）", "私立文系大学（約410万円）", "私立理系大学（約550万円）"], index=2, key="c1_u")
        
        cost1 = get_child_edu_cost(child1_age, child1_k, child1_e, child1_j, child1_h, child1_u)
        total_future_edu_cost += cost1
        child_ages.append(child1_age)
        child_details_text.append(f"第1子({child1_age}歳: 幼稚園-{child1_k[:2]}/小学校-{child1_e[:2]}/中学校-{child1_j[:2]}/高校-{child1_h[:2]}/大学-{child1_u[:3]} ➡ 残り教育費 {cost1:,.0f}円)")

    # 第2子設定
    if child_count >= 2:
        with st.expander("🧒 第2子の年齢・進路設定", expanded=True):
            col_c2_1, col_c2_2 = st.columns(2)
            with col_c2_1:
                child2_age = st.number_input("第2子の現在の年齢（才）", min_value=0, max_value=22, value=4, step=1, key="c2_age")
                child2_k = st.selectbox("幼稚園（3年間）", ["公立（約55万円）", "私立（約105万円）"], index=0, key="c2_k")
                child2_e = st.selectbox("小学校（6年間）", ["公立（約200万円）", "私立（約1,100万円）"], index=0, key="c2_e")
            with col_c2_2:
                child2_j = st.selectbox("中学校（3年間）", ["公立（約160万円）", "私立（約470万円）"], index=0, key="c2_j")
                child2_h = st.selectbox("高校（3年間）", ["公立（約180万円）", "私立（約310万円）"], index=0, key="c2_h")
                child2_u = st.selectbox("大学（4年間）", ["国公立大学（約250万円）", "私立文系大学（約410万円）", "私立理系大学（約550万円）"], index=1, key="c2_u")
            
            cost2 = get_child_edu_cost(child2_age, child2_k, child2_e, child2_j, child2_h, child2_u)
            total_future_edu_cost += cost2
            child_ages.append(child2_age)
            child_details_text.append(f"第2子({child2_age}歳: 幼稚園-{child2_k[:2]}/小学校-{child2_e[:2]}/中学校-{child2_j[:2]}/高校-{child2_h[:2]}/大学-{child2_u[:3]} ➡ 残り教育費 {cost2:,.0f}円)")

    # 第3子設定
    if child_count >= 3:
        with st.expander("👶 第3子の年齢・進路設定", expanded=True):
            col_c3_1, col_c3_2 = st.columns(2)
            with col_c3_1:
                child3_age = st.number_input("第3子の現在の年齢（才）", min_value=0, max_value=22, value=2, step=1, key="c3_age")
                child3_k = st.selectbox("幼稚園（3年間）", ["公立（約55万円）", "私立（約105万円）"], index=0, key="c3_k")
                child3_e = st.selectbox("小学校（6年間）", ["公立（約200万円）", "私立（約1,100万円）"], index=0, key="c3_e")
            with col_c3_2:
                child3_j = st.selectbox("中学校（3年間）", ["公立（約160万円）", "私立（約470万円）"], index=0, key="c3_j")
                child3_h = st.selectbox("高校（3年間）", ["公立（約180万円）", "私立（約310万円）"], index=0, key="c3_h")
                child3_u = st.selectbox("大学（4年間）", ["国公立大学（約250万円）", "私立文系大学（約410万円）", "私立理系大学（約550万円）"], index=0, key="c3_u")
            
            cost3 = get_child_edu_cost(child3_age, child3_k, child3_e, child3_j, child3_h, child3_u)
            total_future_edu_cost += cost3
            child_ages.append(child3_age)
            child_details_text.append(f"第3子({child3_age}歳: 幼稚園-{child3_k[:2]}/小学校-{child3_e[:2]}/中学校-{child3_j[:2]}/高校-{child3_h[:2]}/大学-{child3_u[:3]} ➡ 残り教育費 {cost3:,.0f}円)")

    # 第4子設定
    if child_count >= 4:
        with st.expander("👶 第4子の年齢・進路設定", expanded=True):
            col_c4_1, col_c4_2 = st.columns(2)
            with col_c4_1:
                child4_age = st.number_input("第4子の現在の年齢（才）", min_value=0, max_value=22, value=0, step=1, key="c4_age")
                child4_k = st.selectbox("幼稚園（3年間）", ["公立（約55万円）", "私立（約105万円）"], index=0, key="c4_k")
                child4_e = st.selectbox("小学校（6年間）", ["公立（約200万円）", "私立（約1,100万円）"], index=0, key="c4_e")
            with col_c4_2:
                child4_j = st.selectbox("中学校（3年間）", ["公立（約160万円）", "私立（約470万円）"], index=0, key="c4_j")
                child4_h = st.selectbox("高校（3年間）", ["公立（約180万円）", "私立（約310万円）"], index=0, key="c4_h")
                child4_u = st.selectbox("大学（4年間）", ["国公立大学（約250万円）", "私立文系大学（約410万円）", "私立理系大学（約550万円）"], index=0, key="c4_u")
            
            cost4 = get_child_edu_cost(child4_age, child4_k, child4_e, child4_j, child4_h, child4_u)
            total_future_edu_cost += cost4
            child_ages.append(child4_age)
            child_details_text.append(f"第4子({child4_age}歳: 幼稚園-{child4_k[:2]}/小学校-{child4_e[:2]}/中学校-{child4_j[:2]}/高校-{child4_h[:2]}/大学-{child4_u[:3]} ➡ 残り教育費 {cost4:,.0f}円)")

    # 第5子設定
    if child_count >= 5:
        with st.expander("👶 第5子の年齢・進路設定", expanded=True):
            col_c5_1, col_c5_2 = st.columns(2)
            with col_c5_1:
                child5_age = st.number_input("第5子の現在の年齢（才）", min_value=0, max_value=22, value=0, step=1, key="c5_age")
                child5_k = st.selectbox("幼稚園（3年間）", ["公立（約55万円）", "私立（約105万円）"], index=0, key="c5_k")
                child5_e = st.selectbox("小学校（6年間）", ["公立（約200万円）", "私立（約1,100万円）"], index=0, key="c5_e")
            with col_c5_2:
                child5_j = st.selectbox("中学校（3年間）", ["公立（約160万円）", "私立（約470万円）"], index=0, key="c5_j")
                child5_h = st.selectbox("高校（3年間）", ["公立（約180万円）", "私立（約310万円）"], index=0, key="c5_h")
                child5_u = st.selectbox("大学（4年間）", ["国公立大学（約250万円）", "私立文系大学（約410万円）", "私立理系大学（約550万円）"], index=0, key="c5_u")
            
            cost5 = get_child_edu_cost(child5_age, child5_k, child5_e, child5_j, child5_h, child5_u)
            total_future_edu_cost += cost5
            child_ages.append(child5_age)
            child_details_text.append(f"第5子({child5_age}歳: 幼稚園-{child5_k[:2]}/小学校-{child5_e[:2]}/中学校-{child5_j[:2]}/高校-{child5_h[:2]}/大学-{child5_u[:3]} ➡ 残り教育費 {cost5:,.0f}円)")

        # 自動特定された末子年齢
    child_age = min(child_ages)
    total_future_edu_cost = round(total_future_edu_cost)

    st.write("---")
    st.write("### STEP 3：【住まい連動】住まいの条件・収支の入力")
    st.write("現在の住居費、および万が一の際に「団信（団体信用生命保険）」等でローンがどう返済されるかを考慮した住居費の引き算です。")
    
    col_housing1, col_housing2 = st.columns(2)
    with col_housing1:
        house_type = st.selectbox("住まいのタイプ", ["持ち家（一戸建て）", "持ち家（分譲マンション）", "賃貸（アパート・マンション）"], index=1, key="house_type_t1")
        current_housing_cost = st.slider("現在の住居費（月々のローン・家賃：円）", min_value=0, max_value=300000, value=100000, step=5000, key="current_house_cost_t1")
    with col_housing2:
        living_cost_ex_housing = st.slider("万が一の際、住居費以外に必要な基本生活費（円）", min_value=50000, max_value=500000, value=180000, step=5000, key="living_cost_ex_housing_t1")
        current_premium = st.slider("現在の毎月の【生命・医療・がん・傷害等】総保険料（円）", min_value=0, max_value=100000, value=15000, step=1000, key="premium_t1")

    col_savings1, col_savings2 = st.columns(2)
    with col_savings1:
        savings_deduction = st.slider("万が一の際、現在の貯蓄から補填できる月額（円）", min_value=0, max_value=300000, value=30000, step=5000, key="savings_t1")
    with col_savings2:
        nisa_premium = st.slider("現在の毎月のNISA積立額（円）", min_value=0, max_value=200000, value=30000, step=5000, key="nisa_t1")
        
    st.write("##### 🩹 医療・がん・傷害等のセーフティネット設定")
    col_med1, col_med2 = st.columns(2)
    with col_med1:
        needed_medical_premium = st.slider("見直し後に残す、医療・がん・傷害保険等の合計予算（円/月）", min_value=0, max_value=30000, value=4000, step=1000, key="needed_medical_premium_t1")
    with col_med2:
        st.info("💡 高額療養費制度などの『公的医療保険』をベースに引き算し、先進医療一時金などの『本当に必要な最低限のセーフティネット』を維持するための予算を設定します。")
        
        partner_outsource_cost = 0
    if partner_income > 0:
        st.write("##### 👩‍💼 【共働き限定】配偶者様（妻）に万が一があった場合の設定")
        col_part_out1, col_part_out2 = st.columns(2)
        with col_part_out1:
            partner_outsource_cost = st.slider("万が一の際、家事や育児のサポートとして毎月新たに発生する外注費（円/月）", min_value=0, max_value=150000, value=50000, step=5000, key="partner_outsource_t1")
        with col_part_out2:
            st.info("💡 シッター代、延長保育、家事代行、惣菜代など、片親になった際に発生する『新たな外注費』の目安を設定します。")
        st.write("---")
        
    st.write("##### 📈 新NISAの運用シミュレーション設定")
    col_nisa1, col_nisa2 = st.columns(2)
    with col_nisa1:
        nisa_rate = st.slider("想定運用利回り（年利・%）", min_value=1.0, max_value=10.0, value=4.0, step=0.5, key="nisa_rate_t1")
    with col_nisa2:
        st.info("💡 NISAの想定利回りを1.0%〜10.0%の間でその場でお客様と一緒に変更し、複利の運用予測を提示できます。")

    # 万が一の際の継続住居費計算（団信自動引き算）
    if house_type == "持ち家（一戸建て）":
        future_housing_cost = 0
        housing_explanation = "👉 団体信用生命保険（団信）によりローンは全額免除（0円）となります。※固定資産税や修繕維持費は住居費以外の基本生活費に含まれます。"
    elif house_type == "持ち家（分譲マンション）":
        future_housing_cost = 30000
        housing_explanation = "👉 団信によりローンは全額免除となりますが、マンション特有の「管理費・修繕積立金・駐車場代」等の維持実費として月々30,000円が継続発生すると仮定します。"
    else:
        future_housing_cost = current_housing_cost
        housing_explanation = f"👉 ご遺族のみになっても現在の家賃（月額 {current_housing_cost:,.0f} 円）がそのまま継続発生します。※もし安い部屋へ引っ越す場合は、スライダーの家賃設定を調整してください。"

    # 万が一のご家族の合計必要生活費
    needed_living_cost = future_housing_cost + living_cost_ex_housing

    # 配偶者の手取り月収計算（共働き考慮）
    partner_takehome_monthly = round((partner_income * 10000 * 0.8) / 12)

    # 末子進学（18歳）までの必要年数
    years_to_support = max(18 - child_age, 1)

    # 遺族年金の自動計算
    if child_count == 1:
        base_pension_monthly = 88000
    elif child_count == 2:
        base_pension_monthly = 108000
    else:
        base_pension_monthly = 108000 + (child_count - 2) * 6600

    if "会社員" in job_type:
        kosei_pension_monthly = (annual_income * 10000 * 0.005481 * 25 * 0.75) / 12
        pension_monthly = round(base_pension_monthly + kosei_pension_monthly)
    else:
        pension_monthly = base_pension_monthly

    # 【前半：末子18歳までの期間】
    years_to_18 = max(18 - child_age, 0)
    net_shortfall_monthly_18 = needed_living_cost - pension_monthly - partner_takehome_monthly - savings_deduction
    if net_shortfall_monthly_18 < 0:
        net_shortfall_monthly_18 = 0
    total_living_needed_coverage_18 = net_shortfall_monthly_18 * 12 * years_to_18

    # 【後半：末子18歳～22歳（大学在学中・4年間）】
    if "会社員" in job_type:
        # 厚生年金比例部分 ＋ 中高齢寡婦加算（一律月5.1万円＝年間約61.2万円とする）
        pension_monthly_22 = round(kosei_pension_monthly + 51000)
    else:
        pension_monthly_22 = 0
    
    net_shortfall_monthly_22 = needed_living_cost - pension_monthly_22 - partner_takehome_monthly - savings_deduction
    if net_shortfall_monthly_22 < 0:
        net_shortfall_monthly_22 = 0
    total_living_needed_coverage_22 = net_shortfall_monthly_22 * 12 * 4  # 大学4年間固定

    # 生活費不足の合計額
    total_living_needed_coverage = total_living_needed_coverage_18 + total_living_needed_coverage_22
    ultimate_needed_coverage = total_living_needed_coverage + total_future_edu_cost

    # 保険見直し想定
    new_premium = 4000
    floating_money = current_premium - (new_premium + needed_medical_premium)
    if floating_money < 0:
        floating_money = 0

    # 新NISA積立複利計算（可変利回り）
    total_monthly_nisa = nisa_premium + floating_money
    
    def calc_future_value(monthly, rate, years):
        if rate == 0:
            return monthly * 12 * years
        r_monthly = rate / 12
        n_months = years * 12
        return monthly * ((1 + r_monthly)**n_months - 1) / r_monthly

    fv_base_only = calc_future_value(nisa_premium, nisa_rate / 100.0, years_to_support)
    fv_total = calc_future_value(total_monthly_nisa, nisa_rate / 100.0, years_to_support)
    nisa_diff = fv_total - fv_base_only

    # 共働き配偶者の手取り収入HTMLパーツ
    partner_income_html = ""
    if partner_income > 0:
        partner_income_html = f"<p><b>🙋 共働きによる配偶者様の手取り月収：</b><br>およそ <span class='highlight'>月額 {partner_takehome_monthly:,.0f} 円</span> （配偶者年収 {partner_income} 万円）が家計の支えとして継続されます。</p>"
    else:
        partner_income_html = "<p>※現在は専業主婦・主夫のため、配偶者様の現在の継続収入はありません。</p>"

    st.write("---")
    st.write("### STEP 4：診断結果")

    # 1. 住居と生活費の引き算（土台）
    st.markdown(f"""
    <div class="card">
        <h4>① 万が一の際のご家族の「住居費」と「生活費の土台」</h4>
        <p><b>🏠 お選びいただいた住居タイプ： {house_type}</b><br>
        {housing_explanation}</p>
        <p><b>🏢 国からの遺族年金（お子様 {child_count} 人）：</b><br>
        およそ <span class="highlight">月額 {pension_monthly:,.0f} 円</span> が、末子（一番下の子）が18歳になるまで毎月確実に支給されます。</p>
        {partner_income_html}
    </div>
    """, unsafe_allow_html=True)

    # 2. 教育プラン
    st.markdown(f"""
    <div class="card-nisa">
        <h4>② お子様（{child_count}人）にこれから将来かかる「個別進路別教育費総額」</h4>
        <p>お子様それぞれの現在の年齢から、将来発生する教育資金のみを個別算出した世帯合計額はおよそ <span class="highlight-nisa">約 {total_future_edu_cost:,.0f} 円</span> です（上の子がすでに終えた過去の教育費は、引き算により完全に除外されています）。</p>
        <p style="font-size: 13px; color: #555; margin-bottom: 0;"><b>【個別設定の内訳】</b><br>
        {"<br>".join(child_details_text)}</p>
    </div>
    """, unsafe_allow_html=True)

    # 3. 本当の必要保障額
    st.markdown(f"""
    <div class="card-danger">
        <h4>③ 運命の「引き算」と本当に必要な保障</h4>
        <p>万が一の際のご家族の生活費（住居費 {future_housing_cost:,.0f} 円 ＋ 基本生活費 {living_cost_ex_housing:,.0f} 円 ＝ 合計 {needed_living_cost:,.0f} 円）に対し、国の年金（遺族基礎・厚生年金）、配偶者様の手取り、貯蓄からの補填を引き算して、末子が大学を卒業する22歳までの『本当の生活費不足額』を前後半の2段階で精緻に計算します。</p>
        <ul style="font-size: 14px; margin-bottom: 15px; color: #333; line-height: 1.6;">
            <li><b>【前半：末子18歳までの {years_to_18} 年間】</b><br>
                国の遺族年金（月 {pension_monthly:,.0f} 円）が手厚く支給されるため、生活費の不足額は <b>月額 {net_shortfall_monthly_18:,.0f} 円</b> （前半不足額の合計：{total_living_needed_coverage_18:,.0f} 円）に抑えられます。
            </li>
            <li style="margin-top: 8px;"><b>【後半：末子18歳～22歳（大学在学中の4年間）】</b><br>
                18歳を過ぎると国の「遺族基礎年金」が完全に終了するため、国の受給額は{"厚生年金と中高齢寡婦加算のみ（月額 " + f"{pension_monthly_22:,.0f}" + " 円）" if "会社員" in job_type else "完全に0円（自営業のため）"}へと激減します。<br>
                その結果、大学4年間の生活費不足は <b>月額 {net_shortfall_monthly_22:,.0f} 円</b> へと拡大します（後半不足額の合計：{total_living_needed_coverage_22:,.0f} 円）。
            </li>
        </ul>
        <p style="font-size: 14px; margin-bottom: 12px; color: #333;">
            これら前後半を合算した生活費不足の総額（{total_living_needed_coverage:,.0f} 円）に、将来発生する進路別の世帯合計教育資金（{total_future_edu_cost:,.0f} 円）を加算します。
        </p>
        <p style="font-size: 15px; font-weight: bold; margin-bottom: 0; color: #C62828;">
            <b>〇〇様ご家庭が生命保険（死亡保障）で本当に遺すべき「最適な必要保障総額」は、 <span class="highlight-danger">{ultimate_needed_coverage:,.0f} 円</span></b> となります！
        </p>
    </div>
    """, unsafe_allow_html=True)

    # 4. 保険見直しによるNISA加速効果
    st.markdown(f"""
    <div class="card-nisa">
        <h4>④ 保険の見直しによる「新NISA」の加速効果</h4>
        <p>本当に必要な死亡保障（収入保障保険：月額約 {new_premium:,.0f} 円想定）にスマートに見直し、さらに<b>病気やがん、ケガに備える医療・がん保険等のセーフティネット（月額約 {needed_medical_premium:,.0f} 円）をしっかりと維持・確保</b>した場合…<br>
        すべてのリスクを完璧に守ったうえで、今より毎月 <span class="highlight-nisa">約 {floating_money:,.0f} 円</span> の安全なお財布のゆとり（投資余力）が生まれます！</p>
        <p>この浮いたお金をすべて「新NISA」に上乗せして、末子が18歳になるまで積立運用（年利{nisa_rate}%想定）した場合：<br>
        上乗せをしない場合と比べて、お子様の進学時には <b>投資元本が約 {floating_money * 12 * years_to_support:,.0f} 円</b> 多く積み上がり、<br>
        将来の積立総額（予測）は、なんと <span class="highlight-nisa">約 {nisa_diff:,.0f} 円も多く増える</span> ことになります！</p>
    </div>
    """, unsafe_allow_html=True)

    # 👩‍💼 【共働き必見】配偶者（妻）に万が一があった場合の引き算診断結果（エクスパンダー）
    partner_needed_coverage = 0
    partner_shortfall_monthly_18 = 0
    partner_shortfall_monthly_22 = 0
    partner_needed_coverage_18 = 0
    partner_needed_coverage_22 = 0
    if partner_income > 0:
        # 前半：末子18歳まで
        partner_death_pension = base_pension_monthly
        partner_shortfall_monthly_18 = partner_takehome_monthly + partner_outsource_cost - partner_death_pension
        if partner_shortfall_monthly_18 < 0:
            partner_shortfall_monthly_18 = 0
        partner_needed_coverage_18 = partner_shortfall_monthly_18 * 12 * years_to_18

        # 后半：末子18〜22歳（大学4年間。国の遺族年金は旦那様55歳未満なので完全に0円）
        partner_shortfall_monthly_22 = partner_takehome_monthly + partner_outsource_cost
        partner_needed_coverage_22 = partner_shortfall_monthly_22 * 12 * 4

        partner_needed_coverage = partner_needed_coverage_18 + partner_needed_coverage_22
        
        with st.expander("👩‍💼 【共働き必見】配偶者（妻）に万が一があった場合の『もう一つの引き算』を確認する"):
            st.markdown(f"""
            <div class="card-danger" style="border-left: 5px solid #FF9800 !important;">
                <h4 style="color: #FF9800 !important;">🌸 奥様に万が一の際のご家族の「家計の穴」</h4>
                <p><b>1. 失われる奥様の手取り月収：</b><br>
                およそ <span class="highlight" style="color: #FF9800;">月額 {partner_takehome_monthly:,.0f} 円</span> が一瞬で消失します。</p>
                <p><b>2. 新たに発生する家事・育児外注費：</b><br>
                シッター代や家事代行、惣菜代などとして、およそ <span class="highlight" style="color: #FF9800;">月額 {partner_outsource_cost:,.0f} 円</span> の新しい支出が必要になります。</p>
                <p><b>3. 国からの遺族年金（公的保障の厳しい男女格差）：</b><br>
                18歳未満のお子様（{child_count}人）がいるため、夫でも「遺族基礎年金」は受給できますが（月額 {base_pension_monthly:,.0f} 円）、<br>
                30代現役世代の旦那様は、<b>国の『遺族厚生年金（2階部分）』を1円も受け取ることができません（55歳の壁）。</b></p>
            </div>
            
            <div class="card-danger" style="border-left: 5px solid #E65100 !important;">
                <h4 style="color: #E65100 !important;">⚖️ 引き算した結果、本当に必要な「奥様側の保障額」</h4>
                <p>末子が18歳になるまでと、18歳〜22歳（大学在学中の4年間）の2つの期間に分けて、国の遺族年金（55歳の壁）を踏まえた本当の不足額を精緻に計算します。</p>
                <ul style="font-size: 14px; margin-bottom: 15px; color: #333; line-height: 1.6;">
                    <li><b>【前半：末子18歳までの {years_to_18} 年間】</b><br>
                        国の遺族基礎年金（月 {base_pension_monthly:,.0f} 円）が支給されるため、奥様死亡時の生活費不足は <b>月額 {partner_shortfall_monthly_18:,.0f} 円</b> （前半不足額の合計：{partner_needed_coverage_18:,.0f} 円）
                    </li>
                    <li style="margin-top: 8px;"><b>【後半：末子18歳～22歳（大学4年間）】</b><br>
                        18歳を過ぎると国の「遺族基礎年金」が完全に終了し、旦那様（30代現役）に対する国の保障は <b>完全0円（55歳の壁）</b> になります。<br>
                        そのため、大学4年間の生活費不足は <b>月額 {partner_shortfall_monthly_22:,.0f} 円</b> へと拡大します（後半不足額の合計：{partner_needed_coverage_22:,.0f} 円）。
                    </li>
                </ul>
                <p style="font-size: 14px; margin-bottom: 12px; color: #333;">
                    これら前後半を合わせた、<b>奥様（配偶者）が生命保険で本当に遺すべき「究極の必要保障総額」は、 <span class="highlight-danger" style="color: #E65100 !important;">{partner_needed_coverage:,.0f} 円</span></b> となります！
                </p>
                <p><b>💡 プロからの夫婦W（ダブル）保障のすすめ：</b><br>
                奥様のこの不足額は、高額な死亡保険に入る必要は全くありません。<br>
                <b>月々わずか 1,500円〜2,000円程度</b> の奥様用「収入保障保険（SOMPOひまわり生命等）」を1本プラスするだけで、旦那様（4,000円）と合わせて<b>夫婦2人合計：月額約6,000円</b>という、家計を一切圧迫しない最強のW保障が完成します！</p>
            </div>
            """, unsafe_allow_html=True)

    # 可視化グラフ
    st.write(f"##### 📊 18歳時点（末子進学時）の新NISA資産予測（年利{nisa_rate}%想定）")
    chart_data = pd.DataFrame(
        [fv_base_only, fv_total],
        index=["現在の積立のみ（追加なし）", "保険を見直して積立を上乗せした場合"],
        columns=["積立資産予測（円）"]
    )
    st.bar_chart(chart_data)

    st.write("---")
    st.write("### STEP 5：公式ホームページ相談・予約")
    
    # 診断結果をコピーして公式HPお問合せにペーストするスマートな導線
    result_text = f"""【攻めと守りの家計バランス診断結果（最大5児個別対応・Ver24.0）】
■世帯主様のご年齢：{age_owner}歳（{job_type}）
■お子様の人数：{child_count}人（末子年齢：{child_age}歳 / 期間：{years_to_support}年）
■個別内訳：{'/'.join(child_details_text)}
■住まい：{house_type}（現在住居費：{current_housing_cost:,.0f}円 ➡ 万が一の継続住居費：{future_housing_cost:,.0f}円）
■配偶者様の働き方：{partner_job}（年収：{partner_income}万円）
■国の遺族年金：月額 約{pension_monthly:,.0f}円
■配偶者様手取り収入：月額 約{partner_takehome_monthly:,.0f}円
■将来発生する世帯合計教育資金総額：約{total_future_edu_cost:,.0f}円
■【夫万が一】生活費不足（18歳まで）：月額 約{net_shortfall_monthly_18:,.0f}円\n■【夫万が一】生活費不足（18〜22歳）：月額 約{net_shortfall_monthly_22:,.0f}円
■本当に必要な保障総額（究極の必要保障額）：約{ultimate_needed_coverage:,.0f}円
■見直し後に残す医療・がん等保険料：月額 約{needed_medical_premium:,.0f}円\n■保険見直しで生まれる投資余力：月額 約{floating_money:,.0f}円
■新NISA想定利回り：年利 {nisa_rate}%
■18歳時点のNISA上乗せ効果：約{nisa_diff:,.0f}円
{f'■【奥様万が一】家事育児追加外注費：月額 {partner_outsource_cost:,.0f}円' if partner_income > 0 else ''}
{f'■【奥様万が一】国の遺族基礎年金：月額 約{base_pension_monthly:,.0f}円（遺族厚生年金は受給不可:55歳の壁）' if partner_income > 0 else ''}
{f'■【奥様万が一】不足（18歳まで）：月額 約{partner_shortfall_monthly_18:,.0f}円\n■【奥様万が一】不足（18〜22歳）：月額 約{partner_shortfall_monthly_22:,.0f}円\n■【奥様万が一】奥様側の本当の必要保障総額：約{partner_needed_coverage:,.0f}円' if partner_income > 0 else ''}

この結果をもとに、具体的な家計改善プラン（SOMPOひまわり生命の一社専属プラン等）の相談を希望します。"""

    # ユーザーがスライダーを動かした際、テキストエリアの中身が最新の計算結果に100%確実に同期・リセットされるよう、動的なkeyを設定します（Streamlitの挙動制限への対策）
    dynamic_key = f"textarea_t1_{age_owner}_{child_count}_{child_age}_{job_type}_{annual_income}_{partner_job}_{partner_income}_{house_type}_{current_housing_cost}_{living_cost_ex_housing}_{needed_living_cost}_{net_shortfall_monthly_18}_{net_shortfall_monthly_22}_{current_premium}_{nisa_premium}_{nisa_rate}_{partner_outsource_cost}_{needed_medical_premium}"
    st.text_area("📋 お問合せフォーム送信用 診断結果テキスト（コピーして お問合せフォームに貼り付けてください）", value=result_text, height=220, key=dynamic_key)
    
    st.markdown("""
    <div style="background-color: #E8F5E9; padding: 15px; border-radius: 8px; border: 1px solid #C8E6C9; text-align: center; margin-bottom: 20px;">
        <p style="color: #2E7D32; font-weight: bold; margin-bottom: 5px;">🏢 公式ホームページで予約相談</p>
        <p style="font-size: 14px; color: #333; margin-bottom: 10px;">上記の診断結果をコピーして、以下のボタンから当店公式ホームページ お問合せフォームのに送っていただくと、30分のオンライン・対面無料相談（ライフプラン個別診断）の予約枠を優先確保いたします！</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.link_button("🏢 当店の公式ホームページお問合せに結果を送って相談する", "https://seisompo-agent.com/contact-us/", key="link_button_t1")


with tab2:
    st.write("### STEP 1：働けなくなった際（休職）の基本情報入力")
    
    col_sick1, col_sick2 = st.columns(2)
    with col_sick1:
        sick_job = st.selectbox("世帯主の現在の働き方", ["会社員・公務員（健康保険加入）", "個人事業主・自営業（国民健康保険加入）"], key="sick_job_t2")
        sick_partner_job = st.selectbox("配偶者様の現在の状況", ["配偶者様は働いていない（専業主婦・主夫）", "配偶者様は働いている（共働き）"], key="partner_status_t2")
    with col_sick2:
        sick_salary_monthly = st.slider("現在の毎月の給与（総支給額・万円）", min_value=15, max_value=100, value=35, step=1, key="salary_t2")
        if sick_partner_job == "配偶者様は働いている（共働き）":
            sick_partner_income_monthly = st.slider("配偶者様の現在の毎月の手取り月収（万円）", min_value=5, max_value=80, value=20, step=1, key="partner_income_t2")
        else:
            sick_partner_income_monthly = 0

    # 傷病手当金ロジック
    if "会社員" in sick_job:
        sick_allowance_raw = (sick_salary_monthly * 10000 * 2 / 3)
        sick_allowance_real = (sick_salary_monthly * 10000 * 0.8) # 実質8割効果
        has_allowance = True
    else:
        sick_allowance_raw = 0
        sick_allowance_real = 0
        has_allowance = False

    st.write("---")
    st.write("### STEP 2：医療費と必要生活費の入力")
    
    col_sick3, col_sick4 = st.columns(2)
    with col_sick3:
        sick_living_cost = st.slider("休職中、毎月どうしても必要な最低生活費（円）", min_value=100000, max_value=600000, value=250000, step=10000)
    with col_sick4:
        sick_savings = st.slider("病気などで休職中、現在の貯蓄から取り崩せる月額（円）", min_value=0, max_value=300000, value=30000, step=5000)

    # 不足額（配偶者手取りも考慮）
    sick_partner_income_monthly_yen = sick_partner_income_monthly * 10000
    sick_shortfall = sick_living_cost - sick_allowance_real - sick_partner_income_monthly_yen - sick_savings
    if sick_shortfall < 0:
        sick_shortfall = 0

    st.write("---")
    st.write("### STEP 3：働けなくなった時の診断結果")

    if has_allowance:
        st.markdown(f"""
        <div class="card">
            <h4>① 国（健康保険）から支給される「傷病手当金」</h4>
            <p>もし病気やケガで長期間お仕事を休んだ場合, 国から毎月 <span class="highlight">約 {sick_allowance_raw:,.0f} 円</span>（額面の3分の2）が支給されます。</p>
            <p><b>💡 ここが一番大切なプロの視点：</b><br>
            この傷病手当金は<b>「税金（所得税・住民税）が完全に非課税」</b>であり、休んでいる間の<b>「毎月の社会保険料も免除」</b>されます。<br>
            そのため、実質の手取りベースでは、休業前の手取りの約8割にあたる <b>毎月約 {sick_allowance_real:,.0f} 円</b> が手元に残ることになります。<br>
            <small>※最長で1年6ヶ月（1年半）もの間、確実に国から支給され続けます。日本の会社員の守りは非常に強力です。</small></p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="card-danger">
            <h4>② 休職中の「引き算」と本当に必要な就業不能保障</h4>
            <p>休業中の必要生活費（月額 {sick_living_cost:,.0f} 円）から、国の手厚い傷病手当金（{sick_allowance_real:,.0f} 円）と、奥様の手取り収入（{sick_partner_income_monthly_yen:,.0f} 円）、現在の貯蓄補填（{sick_savings:,.0f} 円）をすべて引き算すると…<br>
            1年半以内に発生する本当の不足額は、わずか <span class="highlight-danger">月額 {sick_shortfall:,.0f} 円</span> となります！</p>
            <p><b>🛡️ 民間保険（就業不能保険）の賢い選び方：</b><br>
            1. 1年半以内の生活費については、この月々の不足額 <b>{sick_shortfall:,.0f} 円</b> のみ（または数ヶ月分の生活貯蓄）を用意すれば安心です。<br>
            2. 民間の高い就業不能保険で本格的に備えるべきは、「1年半を超えても万が一仕事に戻れないほど重度な障害が残ってしまった場合」のリスクのみとなります。<br>
            <small>※「働けなくなったらすぐ無収入になるから、月々何十万円も出る高い保険に入らなきゃ」という不安に煽られた契約は一切不要です。</small></p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="card-danger">
            <h4>⚠️ 個人事業主・フリーランスの方の生活防衛リスク</h4>
            <p>大変わが国での重要な事実として、個人事業主の方が加入する「国民健康保険」には、<b>傷病手当金が原則ありません（支給額 0円）。</b></p>
            <p>つまり、病気やケガでお仕事を休まれた瞬間から、国の保障は「0円」となり、ご家族の必要生活費（月額 {sick_living_cost:,.0f} 円）が、そのままダイレクトに家計への大打撃となります。<br>
            自営業者の方こそ、民間生保の「就業不能保険（月々15万〜20万円支給タイプ）」や「医療保険・医療費用特約」によるセーフティネットの構築が最優先課題となります。</p>
        </div>
        """, unsafe_allow_html=True)

    # まとめのアドバイス
    st.info("💡 会社員であれば1年半の傷病手当金があり、さらに共働きの収入があれば、医療・就業不能保険は最低限に抑えられます。その浮いた保険料を新NISAに回すことこそ、最も賢い家計の防衛策になります！")
