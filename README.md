AI Parking Spot Finder

Find the best parking spot near you in seconds.

Problem

Finding parking is a common everyday issue.
People often spend unnecessary time searching for available spots, unsure whether they are free or paid, and end up parking far from their destination.

Solution

This application helps users quickly find nearby parking spots using their current location or a destination.
It provides clear information about distance, type of parking, and directions.

Features
Use current location or enter destination
View nearby parking spots on an interactive map
Identify free street parking and paid parking
Highlights best free and best paid options
Distance displayed in miles
One-click directions using Google Maps
Filter options: Free Only, Paid Only, All
Tech Stack
Python
Streamlit
Google Maps API (Places and Geocoding)
Folium
Geopy
JavaScript (browser geolocation)
How to Run
git clone https://github.com/123Rohit123/ai-parking-finder.git
cd ai-parking-finder

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
Environment Variables

Create a .env file:

GOOGLE_MAPS_API_KEY=your_api_key_here
Future Improvements
Real-time parking availability
Dynamic pricing integration
Smart recommendation system
Parking difficulty prediction
