import base64, json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
GREEN, GREY, RED, GOLD = "#055A34", "#8A8D8F", "#B23A48", "#B8892E"
st.set_page_config("وحدة التخصصات الإدارية والإنسانية", "🎭", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;700&display=swap');
.stApp{direction:rtl;text-align:right}
.stApp p,.stApp h1,.stApp h2,.stApp h3,.stApp li,.stApp label,.stApp button{font-family:'IBM Plex Sans Arabic',sans-serif}
.js-plotly-plot,[data-testid="stDataFrame"]{direction:ltr}
.hero{display:flex;gap:28px;align-items:center;flex-wrap:wrap;background:#055A34;border-radius:6px 6px 60px 6px;padding:26px;border-bottom:5px solid #B8892E}
.hero img{width:170px;background:#fff;padding:10px;border-radius:6px}
.hero h1,.hero p{color:#fff;margin:0;padding:4px 0}
[data-testid="stMetric"]{border-top:3px solid #055A34;padding-top:10px}
</style>""", unsafe_allow_html=True)

# حماية اختيارية: أضف password في Secrets على Streamlit Cloud
try:
    password = st.secrets.get("password")
except Exception:
    password = None
if password and st.text_input("كلمة المرور", type="password") != password:
    st.stop()

logo = base64.b64encode((ROOT / "assets/kku_logo.png").read_bytes()).decode()
st.markdown(f"""<div class="hero"><img src="data:image/png;base64,{logo}">
<div><h1>وحدة التخصصات الإدارية والإنسانية</h1>
<p>الكلية التطبيقية برجال ألمع، جامعة الملك خالد</p>
<p>تقرير الفصل الدراسي الأول 2026–2027</p></div></div>""", unsafe_allow_html=True)

df = pd.DataFrame(json.loads((ROOT / "courses.json").read_text(encoding="utf-8")))
exam = st.radio("الاختبار", df.exam.unique(), horizontal=True)
df = df[df.exam == exam].copy()
df["pass_rate"] = (df.passed / df.sat * 100).round(1)
df["avg_pct"] = (pd.to_numeric(df["avg"]) / df["max"] * 100).round(1)
df["label"] = df["name"] + " - " + df["teacher"]

def show(fig, h=380):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=50, b=10),
                      font_family="IBM Plex Sans Arabic", title_x=0.5)
    st.plotly_chart(fig, use_container_width=True)

def html_bars(title, rows, color, top=100, unit="%"):
    out = f'<h3>{title}</h3>'
    for name, sub, v in rows:
        out += ('<div style="margin:0 0 16px">'
                '<div style="display:flex;justify-content:space-between;gap:16px;line-height:1.7">'
                f'<div><b>{name}</b><br><small style="opacity:.75">{sub}</small></div>'
                f'<b style="white-space:nowrap;align-self:end"><bdi>{v:g}{unit}</bdi></b></div>'
                '<div style="background:rgba(128,128,128,.2);height:12px;border-radius:6px">'
                f'<div style="width:{v / top * 100:.1f}%;background:{color};height:12px;border-radius:6px"></div></div></div>')
    st.markdown(out, unsafe_allow_html=True)

def bars(col, title, color):
    d = df.dropna(subset=[col]).sort_values(col, ascending=False)
    html_bars(title, zip(d["name"], d["teacher"], d[col]), color)

t1, t2, t3, t4 = st.tabs(["نظرة عامة", "البرنامج والطالبات", "المقررات", "خطة التحسين"])

with t1:
    c = st.columns(4)
    c[0].metric("تقارير المقررات والشعب", len(df))
    c[1].metric("نسبة النجاح الموزونة", f"{df.passed.sum() / df.sat.sum() * 100:.1f}%")
    c[2].metric("متوسط أداء المقررات", f"{df.avg_pct.mean():.1f}%")
    c[3].metric("حالات دون درجة النجاح", int((df.sat - df.passed).sum()))
    st.caption("نسبة النجاح = الناجحات ÷ المختبرات. الأعداد حالات في المقررات وليست طالبات دون تكرار.")
    bars("pass_rate", "نسبة النجاح حسب المقرر", GREEN)
    bars("avg_pct", "متوسط الدرجات (%)", GOLD)
    st.caption("لا يظهر متوسط مهارات الاتصال لأنه قيد التحقق.")

with t2:
    st.subheader("برنامج فن المسرح، دبلوم متوسط")
    status = {"منتظمات": 51, "منسحبات": 16, "مؤجلات": 3, "معتذرات": 1}
    c = st.columns(5)
    c[0].metric("المستجدات", 71)
    for col, (k, v) in zip(c[1:], status.items()):
        col.metric(k, v, f"{v / 71 * 100:.1f}% من المستجدات", delta_color="off")
    a, b = st.columns(2)
    with a:
        show(go.Figure(go.Pie(labels=list(status), values=list(status.values()), hole=.62,
             marker_colors=[GREEN, RED, GOLD, GREY])).update_layout(title="حالة المستجدات"))
    with b:
        html_bars("المتوقع تخرجهن نهاية الفصل (7)",
                  [("إدارة الأعمال", "", 1), ("المشاريع السياحية والترفيه", "", 1),
                   ("التسويق الإلكتروني", "", 5)], GREEN, top=5, unit="")

with t3:
    r = df[df.label == st.selectbox("اختر المقرر", df.label)].iloc[0]
    st.write(f"**أستاذ المقرر:** {r.teacher}")
    c = st.columns(4)
    c[0].metric("المسجلات", int(r.registered))
    c[1].metric("المختبرات", int(r.sat))
    c[2].metric("نسبة النجاح", f"{r.pass_rate:.1f}%")
    c[3].metric("المتوسط", "قيد التحقق" if pd.isna(r.avg_pct) else f"{r['avg']:g} من {r['max']}")
    if pd.notna(r.low):
        st.write(f"**أدنى درجة:** {r.low:g}" + (f"، **أعلى درجة:** {r.high:g}" if pd.notna(r.high) else ""))
    st.success(f"**نقاط القوة:** {r.strength}")
    st.warning(f"**جوانب القصور:** {r.weak}")
    st.info(f"**الإجراء العلاجي:** {r.action}")

with t4:
    st.subheader("مقررات لها أولوية المتابعة")
    low = df[(df.pass_rate < 90) | (df.avg_pct < 70)]
    for r in low.itertuples():
        st.write(f"- **{r.label}**: النجاح {r.pass_rate}%. {r.action}.")
    plan = df[["label", "weak", "action"]].rename(
        columns={"label": "المقرر", "weak": "جانب القصور", "action": "الإجراء"})
    st.table(plan.set_index("المقرر"))
    st.download_button("تنزيل بيانات المقررات CSV",
        df.drop(columns="label").to_csv(index=False).encode("utf-8-sig"), "unit_courses.csv")
