from streamlit_option_menu import option_menu
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px


df=pd.read_excel(r"C:\Users\Paranthaman\Downloads\Sample Data.xls")

def preprocessing():
    df['Transaction Bank'] = df['Transaction Bank'] .fillna('Not provided')
    df['Product Amount with GST']=df['Product Amount with GST'] . ffill()
    df['Coupon code']=df['Coupon code'].fillna(' No Use')
    df['Payment Mode'] = df['Payment Mode'] .fillna('Not provided')
    return df
df=preprocessing()


def month_sales():
    df['sales_month']=df['Sales Date'].dt.month
    df['sales_day']=df['Sales Date'].dt.date

    return df
df=month_sales()

def order():
    total_order = len(df)
    return total_order

total_order=order()

def process():
    df['is_paid_']=df['Payment Status'].isin(['paid'])
    paid_order=df['is_paid_'].sum()
    total_revenue=df.loc[df['is_paid_'],'Product Amount with GST'].sum()
    aov=total_revenue/paid_order if paid_order > 0 else np.nan
    return paid_order , aov , total_revenue
paid_order , aov ,total_revenue=process()

unique_users = df['User ID'].nunique()
coupon_users = df[df['Coupon code'] != 'No Coupon']['User ID'].nunique()
st.set_page_config(layout='wide')
st.title("Sales Performance Analyse")

select=option_menu("main menu",["Home","Data Explore","Maxi_data",'Action'])
if select=='Data Explore':
   
    
    st.subheader("Pick the Process" )
    tab1,tab2,tab3,tab4,tab5=st.tabs(['KPI Summary',"Sales Trend Over Time","Sales by Payment Mode","Sales by Source","Coupon_Usage"])
    
    with tab1:
        col1,col2,col3=st.columns(3)
        col1.metric("💰 Total Revenue", f"₹{total_revenue:,.0f}")
        col2.metric("🛒 Total Orders", f"{total_order}")
        col3.metric("✅ Paid Orders", f"{paid_order}")
        col1,col2,col3=st.columns(3)
        col1.metric("📊 Average Order Value (AOV)", f"₹{aov:,.0f}")
        col2.metric("🎟️ Used Coupon", coupon_users)
        col3.metric("👤 Unique Users", unique_users)
    with tab2:
    
        # --- SALES TRENDS OVER TIME ---
        sales_trend = df.groupby(df['Sales Date'].dt.date)['Product Amount with GST'].sum().reset_index()
        fig_trend = px.line(sales_trend, x='Sales Date', y='Product Amount with GST',
                            title="📅 Daily Sales Trend", markers=True)
        st.plotly_chart(fig_trend, use_container_width=True)


    with tab3:
        fig_payment = px.bar(df.groupby('Payment Mode')['Product Amount with GST'].sum().reset_index(),
                            x='Payment Mode', y='Product Amount with GST',
                            title="💳 Sales by Payment Mode", color='Payment Mode')
        st.plotly_chart(fig_payment, use_container_width=True)

        payment_status = df['Payment Status'].value_counts().reset_index()
        payment_status.columns = ['Payment Status', 'Count']
        fig3 = px.bar(payment_status, x='Payment Status', y='Count', title="Payment Status Distribution", text_auto=True)
        st.plotly_chart(fig3, use_container_width=True)


    with tab4:

        fig_source = px.pie(df, names='Source', values='Product Amount with GST',
                    title="🌐 Sales Distribution by Source")
        st.plotly_chart(fig_source, use_container_width=True)

    with tab5:
        coupon_usage = df['Coupon code'].value_counts().reset_index()
        coupon_usage.columns = ['Coupon Code', 'Count']
        fig3 = px.pie(coupon_usage, names='Coupon Code', values='Count', title="Coupon Usage Distribution")
        st.plotly_chart(fig3, use_container_width=True)

if select == "Maxi_data":

    top_products = (
    df.groupby('Product Code')['Product Amount with GST'].sum()
    .sort_values(ascending=False).head(10).reset_index()
)
    col1,col2=st.columns(2)
    with col1:
        st.table(top_products)
        fig5 = px.bar(top_products, x='Product Code', y='Product Amount with GST', title="Top 10 Products by Revenue", text_auto='.2s')
    with col2:
        st.plotly_chart(fig5, use_container_width=True)

    sales_trend = df.groupby(df['sales_month'])['Product Amount with GST'].sum().reset_index()
    col1,col2=st.columns(2)
    with col1:
        st.table(sales_trend)
    with col2:
        pie_1=px.pie(sales_trend,names='sales_month',values='Product Amount with GST',
                        title="🌐 Sales by month")
        st.plotly_chart(pie_1, use_container_width=True)

    payment=df['Payment Mode'].value_counts().reset_index().head(3)
    col1,col2=st.columns(2)
    with col1:
        st.table(payment)
    with col2:
        payment_mode = df['Payment Mode'].value_counts().reset_index().head(3)
        payment_mode.columns = ['Payment Mode', 'Count']
        pay = px.pie(payment_mode, names='Payment Mode',values='Count',title="Top 3 PayMent")
        st.plotly_chart(pay, use_container_width=True)
    coupon_usage_1 = df['Coupon code'].value_counts().reset_index().head(3)
    coupon_usage_1.columns = ['Coupon Code', 'Count']
    coupon = px.pie(coupon_usage_1, names='Coupon Code', values='Count', title="Coupon Usage Distribution")
    st.plotly_chart(coupon, use_container_width=True)
    st.subheader("📈 Actionable Insights")
if select == 'Action':
    if paid_order == 0:
        st.warning("No paid orders found in the selected date range.")
    else:
        insights = []
        if aov < 500:
            insights.append("🔹 Consider increasing minimum order value or bundling products to raise AOV.")
        if df['Payment Mode'].value_counts().idxmax() == 'Not provided':
            insights.append("🔹 Many transactions have missing payment mode — ensure accurate data collection.")
        if df['Source'].value_counts().idxmax():
            top_source = df['Source'].value_counts().idxmax()
            insights.append(f"🔹 {top_source} drives most sales — increase ad budget or offers for this channel.")
        if len(insights) == 0:
            insights.append("✅ Sales performance looks consistent. Continue optimizing customer engagement.")
        
        for insight in insights:
            st.markdown(insight)
        st.markdown(""" 📈 Sales Insights
    - **Month-on-Month Growth:** Identify months with high spikes (e.g., festival or promotion months).
    - **Peak Days:** Increase marketing activity before peak sales days""")
        st.markdown("""### 💳 Payment Insights
    - **Encourage Digital Payments:** Offer incentives for UPI/Online modes to reduce COD dependency.
    - **Payment Failures:** Investigate reasons for 'Initiated' or 'Refund' statuses.
   ### 🎯 Marketing & Source Insights
    - **Top Channels:** Double marketing spend on top-performing sources.
    - **Low-Performing Sources:** Optimize or discontinue underperforming ones.

    ### 🧾 Product Insights
    - **Focus on Top 10 Products:** Upsell & cross-sell related products.
    - **Coupon Strategy:** Introduce new user coupons or loyalty points for retention.

    ### 🚀 Action Plan
    - Create time-bound promotions during high-sales months.
    - Personalized email offers to repeat customers.
    - Analyze refund patterns to improve product satisfaction.
    """)
if select == 'Home':
    st.title("💼 Sales Performance Analysis & Insights")


    st.markdown("""
    Welcome to the **Sales Performance Analysis Dashboard** —  
    an interactive tool to explore sales data, uncover key insights, and drive better business decisions.
    """)

    # 💡 PROJECT IDEA
    st.subheader("💡 Project Idea")
    st.markdown("""
    This dashboard analyzes **sales performance** across multiple dimensions such as  
    **time (month/day), payment mode, source, and coupon usage.**  

    It helps businesses:
    - Track overall revenue, order volume, and user engagement  
    - Identify top-performing products and sales sources  
    - Understand customer payment preferences  
    - Generate actionable insights to improve marketing and sales strategies
    """)

    # ⚙️ TECHNOLOGIES USED
    st.subheader("⚙️ Technologies & Tools Used")
    st.markdown("""
    - 🐍 **Python** – Data cleaning, preprocessing, and analysis  
    - 📊 **Pandas & NumPy** – Data manipulation and KPI calculations  
    - 📈 **Plotly** – Interactive charts and data visualizations  
    - 🌐 **Streamlit** – Web app framework for dashboard UI  
    - 📘 **Excel / CSV** – Data source for sales transactions  
    - 🧠 **Data Analytics Concepts** – AOV, revenue trend, source analysis, coupon effectiveness  
    """)

    # 🎯 KEY FEATURES
    st.subheader("🎯 Key Features")
    st.markdown("""
    - Real-time filters by month, payment mode, and source  
    - KPI metrics (Total Revenue, Paid Orders, AOV, Coupon Users)  
    - Interactive charts: Monthly Revenue, Top Products, Payment Mode Trends  
    - Automated business insights to improve sales strategy  
    - Export filtered data as CSV  
    """)