import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# 🎨 Кастомные стили
st.set_page_config(page_title="Интерполятор рельефа", layout="wide")
st.markdown("""
<style>
    .main-header {font-size: 2rem; font-weight: 700; color: #1E293B; margin-bottom: 1rem;}
    .metric-box {background: #F1F5F9; padding: 1rem; border-radius: 12px; border-left: 4px solid #2563EB;}
    .number-input input {font-family: 'JetBrains Mono', monospace !important; font-size: 1rem !important;}
    .stDataFrame {font-family: 'JetBrains Mono', monospace; border-radius: 8px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🏔️ Интерполятор высотных отметок</div>', unsafe_allow_html=True)

col_input, col_results = st.columns([1, 1])

with col_input:
    st.subheader("📥 Ввод данных")
    
    h1 = st.number_input("Высота точки A (м)", min_value=-500.0, max_value=9000.0, value=144.000, step=0.001, format="%.3f")
    h2 = st.number_input("Высота точки B (м)", min_value=-500.0, max_value=9000.0, value=145.000, step=0.001, format="%.3f")
    D = st.number_input("Расстояние A→B (м)", min_value=0.1, value=100.0, step=1.0, format="%.1f")
    
    st.markdown("💡 **Запросить высоту** (введите через запятую или диапазон `старт:стоп:шаг`):")
    distances_str = st.text_input("", value="25, 50, 75", placeholder="например: 10, 35, 90 или 0:100:20")
    
    col_btn1, col_btn2 = st.columns(2)
    calc_btn = col_btn1.button("▶️ Рассчитать", type="primary")
    clear_btn = col_btn2.button("🔄 Очистить")

with col_results:
    st.subheader("📊 Результаты")
    
    if clear_btn:
        st.rerun()
    
    if calc_btn and D > 0:
        try:
            # Парсинг ввода расстояний
            if ":" in distances_str:
                parts = distances_str.split(":")
                start, stop, step = float(parts[0]), float(parts[1]), float(parts[2])
                query_distances = [round(x, 2) for x in range(int(start), int(stop) + 1, int(step))]
            else:
                query_distances = [float(x.strip()) for x in distances_str.split(",") if x.strip()]
            
            # Валидация
            if any(d < 0 or d > D for d in query_distances):
                st.error("⚠️ Некоторые расстояния выходят за пределы отрезка A→B.")
                query_distances = [max(0, min(D, d)) for d in query_distances]
            
            # Расчёты
            gradient = (h2 - h1) / D
            results = []
            for d in query_distances:
                h = h1 + gradient * d
                results.append({"Расстояние (м)": d, "Высота (м)": h, "Уклон (%)": gradient * 100})
            
            df = pd.DataFrame(results)
            
            # Вывод метрик
            st.markdown('<div class="metric-box">', unsafe_allow_html=True)
            st.metric("✅ Искомая высота (первая точка)", f"{results[0]['Высота (м)']:.3f} м")
            st.metric("📉 Средний уклон профиля", f"{gradient*100:.2f}%")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # График
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[0, D], y=[h1, h2], mode='lines+markers', name='Профиль',
                line=dict(color='#2563EB', width=3), marker=dict(size=8)
            ))
            fig.add_trace(go.Scatter(
                x=df["Расстояние (м)"], y=df["Высота (м)"], mode='markers', name='Расчётные точки',
                marker=dict(color='#F59E0B', size=10, symbol='diamond')
            ))
            fig.update_layout(
                xaxis_title="Расстояние от точки A (м)",
                yaxis_title="Высота (м)",
                hovermode="x unified",
                margin=dict(l=40, r=20, t=30, b=40),
                height=350,
                template="plotly_white"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Таблица
            st.dataframe(df.style.format({"Высота (м)": "{:.3f}", "Уклон (%)": "{:.2f}"}), use_container_width=True, height=250)
            
            # Экспорт
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Скачать CSV", csv, "terrain_profile.csv", "text/csv", key="download-csv")
            
        except Exception as e:
            st.error(f"❌ Ошибка ввода данных: {str(e)}")
    elif calc_btn:
        st.warning("⚠️ Укажите расстояние A→B больше 0")
