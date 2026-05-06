AI Parking Spot Finder

Find the best parking spot near you in seconds — no more driving around endlessly.

The Problem

Finding parking is a daily frustration.

You reach your destination and then spend 10–15 minutes:

Searching for a spot
Not knowing if it’s free or paid
Parking far away unnecessarily
The Solution

This project uses AI and Maps APIs to instantly recommend the best parking options nearby.

Features
Use your current location or enter a destination
Interactive map with nearby parking spots
Identify free street parking vs paid parking
Highlights:
Best Free Parking
Best Paid Parking
Distance in miles
One-click Google Maps directions
Smart filtering:
Free Only
Paid Only
All
Tech Stack
Python
Streamlit
Google Maps API (Places + Geocoding)
Folium (Maps)
Geopy
JavaScript (for live location)
How to Run Locally
git clone https://github.com/123Rohit123/ai-parking-finder.git
cd ai-parking-finder

python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows

pip install -r requirements.txt

streamlit run app.py
Environment Variables

Create a .env file:

GOOGLE_MAPS_API_KEY=your_api_key_here

Why This Project Stands Out
Solves a real-world everyday problem
Combines practical APIs with intelligent logic
Focus on clean user experience
Demonstrates full-stack capability
Future Improvements
Real-time parking availability
Live pricing integration
AI-based best spot prediction
Parking difficulty heatmap