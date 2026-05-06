import streamlit as st
import requests
import os
from dotenv import load_dotenv
from geopy.distance import geodesic
import folium
from streamlit_folium import st_folium
from streamlit_js_eval import streamlit_js_eval

load_dotenv()
API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

st.set_page_config(page_title="AI Parking Finder", layout="wide")

# ---------- UI ----------
st.markdown("""
<style>

/* Make ALL labels white */
label, .stTextInput label, .stSelectbox label {
    color: white !important;
    font-weight: 500;
}

/* Also fix placeholder text visibility */
input::placeholder {
    color: rgba(255,255,255,0.7) !important;
}

/* Dropdown text */
div[data-baseweb="select"] {
    color: black !important;
}

.stApp {
    background-image: url("https://images.unsplash.com/photo-1506521781263-d8422e82f27a");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.6);
    backdrop-filter: blur(3px);
    z-index: 0;
}

.block-container {
    position: relative;
    z-index: 1;
    max-width: 1100px;
}

h1 {
    color: white !important;
}

/* White gradient cards */
.result-card {
    background: linear-gradient(135deg, #ffffff, #f3f4f6);
    border-radius: 16px;
    padding: 16px;
    color: black;
    margin-bottom: 12px;
}

.badge-free {
    background: #dcfce7;
    color: #166534;
    padding: 4px 10px;
    border-radius: 8px;
}

.badge-paid {
    background: #fee2e2;
    color: #991b1b;
    padding: 4px 10px;
    border-radius: 8px;
}

.stButton>button {
    border-radius: 10px;
    background: grey;
    color: black;
}
</style>
""", unsafe_allow_html=True)

st.title("AI Parking Spot Finder")

# ---------- SESSION ----------
if "parking_data" not in st.session_state:
    st.session_state.parking_data = None
if "user_location" not in st.session_state:
    st.session_state.user_location = None
if "geo_requested" not in st.session_state:
    st.session_state.geo_requested = False

# ---------- LOCATION ----------
if st.button("Use your current location"):
    st.session_state.geo_requested = True

if st.session_state.geo_requested:
    loc = streamlit_js_eval(
        js_expressions="""
        new Promise((resolve) => {
            navigator.geolocation.getCurrentPosition(
                (pos) => resolve({lat: pos.coords.latitude, lng: pos.coords.longitude}),
                (err) => resolve(null)
            );
        })
        """,
        key="geo"
    )

    if loc:
        st.session_state.user_location = (loc["lat"], loc["lng"])
        st.session_state.geo_requested = False
        st.success("Location captured")
        st.rerun()
    else:
        st.warning("Waiting for location permission...")

destination = st.text_input("Enter destination (optional)")

# ---------- FILTER ----------
filter_option = st.selectbox("Filter Parking", ["All", "Free Only", "Paid Only"])

# ---------- BUTTONS ----------
c1, c2 = st.columns(2)
with c1:
    find_clicked = st.button("Find Parking")
with c2:
    if st.button("Reset"):
        st.session_state.parking_data = None
        st.session_state.user_location = None
        st.rerun()

# ---------- FUNCTIONS ----------
def get_lat_lng(place):
    url = f"https://maps.googleapis.com/maps/api/geocode/json?address={place}&key={API_KEY}"
    res = requests.get(url).json()
    loc = res["results"][0]["geometry"]["location"]
    return loc["lat"], loc["lng"]

def find_parking(lat, lng):
    keywords = ["street parking", "public parking", "parking"]
    results = []
    for k in keywords:
        url = f"https://maps.googleapis.com/maps/api/place/nearbysearch/json?location={lat},{lng}&radius=1500&keyword={k}&key={API_KEY}"
        res = requests.get(url).json()
        results.extend(res.get("results", []))
    return results

def classify(name):
    name = name.lower()
    if "street" in name:
        return "Free", ""
    if "meter" in name:
        return "Paid", "$1–3/hr"
    if "garage" in name:
        return "Paid", "$5–20/hr"
    return "Free", ""

# ---------- SEARCH ----------
if find_clicked:

    if st.session_state.user_location:
        lat, lng = st.session_state.user_location
    elif destination:
        lat, lng = get_lat_lng(destination)
    else:
        st.warning("Click 'Use your current location' or enter destination")
        st.stop()

    raw = find_parking(lat, lng)

    seen = set()
    data = []

    for r in raw:
        key = f"{r['name']}-{r.get('vicinity')}"
        if key in seen:
            continue
        seen.add(key)

        p_lat = r["geometry"]["location"]["lat"]
        p_lng = r["geometry"]["location"]["lng"]

        dist = geodesic((lat, lng), (p_lat, p_lng)).miles
        typ, price = classify(r["name"])

        data.append({
            "name": r["name"],
            "lat": p_lat,
            "lng": p_lng,
            "distance": round(dist, 2),
            "type": typ,
            "price": price
        })

    free = sorted([d for d in data if d["type"] == "Free"], key=lambda x: x["distance"])
    paid = sorted([d for d in data if d["type"] == "Paid"], key=lambda x: x["distance"])

    st.session_state.parking_data = {"free": free, "paid": paid}
    st.session_state.user_location = (lat, lng)

# ---------- DISPLAY ----------
if st.session_state.parking_data:

    lat, lng = st.session_state.user_location
    free = st.session_state.parking_data["free"]
    paid = st.session_state.parking_data["paid"]

    # ✅ BEST CARDS
    c1, c2 = st.columns(2)

    if free:
        f = free[0]
        with c1:
            st.markdown(f"""
            <div class="result-card">
            <b>Best Free Parking</b><br><br>
            {f['name']}<br>
            {f['distance']} miles<br>
            <span class="badge-free">Free</span><br><br>
            <a href="https://www.google.com/maps/dir/?api=1&destination={f['lat']},{f['lng']}" target="_blank">
            Get Directions
            </a>
            </div>
            """, unsafe_allow_html=True)

    if paid:
        p = paid[0]
        with c2:
            st.markdown(f"""
            <div class="result-card">
            <b>Best Paid Parking</b><br><br>
            {p['name']}<br>
            {p['distance']} miles<br>
            <span class="badge-paid">Paid</span><br>
            Price: {p['price']}<br><br>
            <a href="https://www.google.com/maps/dir/?api=1&destination={p['lat']},{p['lng']}" target="_blank">
            Get Directions
            </a>
            </div>
            """, unsafe_allow_html=True)

    # FILTER
    if filter_option == "Free Only":
        display_list = free[:5]
    elif filter_option == "Paid Only":
        display_list = paid[:5]
    else:
        display_list = free[:5] + paid[:5]

    # MAP
    m = folium.Map(location=[lat, lng], zoom_start=15)
    folium.Marker([lat, lng], tooltip="You").add_to(m)

    for d in display_list:
        color = "green" if d["type"] == "Free" else "red"

        popup = f"""
        <b>{d['name']}</b><br>
        {d['distance']} miles<br>
        {d['type']}<br>
        {"Price: " + d['price'] if d['type']=="Paid" else ""}
        """

        folium.Marker([d["lat"], d["lng"]], popup=popup, icon=folium.Icon(color=color)).add_to(m)

    st_folium(m, width=1200, height=600)

    # LIST
    c1, c2 = st.columns(2)

    for i, d in enumerate(display_list):
        col = c1 if i % 2 == 0 else c2

        badge = '<span class="badge-free">Free</span>' if d["type"] == "Free" else '<span class="badge-paid">Paid</span>'

        with col:
            st.markdown(f"""
            <div class="result-card">
            <b>{d['name']}</b><br><br>
            Distance: {d['distance']} miles<br>
            {badge}<br>
            {f"Price: {d['price']}<br>" if d['type']=="Paid" else ""}
            <a href="https://www.google.com/maps/dir/?api=1&destination={d['lat']},{d['lng']}">
            Get Directions
            </a>
            </div>
            """, unsafe_allow_html=True)