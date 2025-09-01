import plotly.graph_objects as go
import pandas as pd
import math
from enum import Enum

class GraphObject(Enum):
    POPULATION = "LP"
    GDP = "NGDPD"

GDP_DATA = "cleaned_output.xlsx"
CORDS_DATA = "country-cords.csv"
YEARS = [str(year) for year in range(1980, 2025)]

ignore_countries = ["West Bank and Gaza", "Kosovo"]
# Get country coordinates
cords_df = pd.read_csv(CORDS_DATA)
country_coords = {
    row['Country']: {'Latitude': row['Latitude (average)'], 'Longitude': row['Longitude (average)']}
    for _, row in cords_df.iterrows()
}

def interpolate_positions(start_lat, start_lon, end_lat, end_lon, steps=5):
    """
    Interpolate between two positions on a sphere using great circle interpolation
    """
    # Convert to radians
    lat1, lon1 = math.radians(start_lat), math.radians(start_lon)
    lat2, lon2 = math.radians(end_lat), math.radians(end_lon)
    
    # Calculate great circle distance
    d = math.acos(math.sin(lat1) * math.sin(lat2) + 
                  math.cos(lat1) * math.cos(lat2) * math.cos(lon2 - lon1))
    
    # Handle case where points are very close
    if d < 1e-6:
        return [(start_lat, start_lon)] * steps
    
    interpolated = []
    for i in range(steps):
        f = i / (steps - 1) if steps > 1 else 0
        
        # Spherical linear interpolation (slerp)
        a = math.sin((1 - f) * d) / math.sin(d)
        b = math.sin(f * d) / math.sin(d)
        
        x = a * math.cos(lat1) * math.cos(lon1) + b * math.cos(lat2) * math.cos(lon2)
        y = a * math.cos(lat1) * math.sin(lon1) + b * math.cos(lat2) * math.sin(lon2)
        z = a * math.sin(lat1) + b * math.sin(lat2)
        
        # Convert back to lat/lon
        lat = math.atan2(z, math.sqrt(x**2 + y**2))
        lon = math.atan2(y, x)
        
        interpolated.append((math.degrees(lat), math.degrees(lon)))
    
    return interpolated

def interpolate_positions(start_lat, start_lon, end_lat, end_lon, steps=10):
    """
    Interpolate between two positions on a sphere using great circle interpolation
    """
    # Convert to radians
    lat1, lon1 = math.radians(start_lat), math.radians(start_lon)
    lat2, lon2 = math.radians(end_lat), math.radians(end_lon)
    
    # Calculate great circle distance
    d = math.acos(math.sin(lat1) * math.sin(lat2) + 
                  math.cos(lat1) * math.cos(lat2) * math.cos(lon2 - lon1))
    
    # Handle case where points are very close
    if d < 1e-6:
        return [(start_lat, start_lon)] * steps
    
    interpolated = []
    for i in range(steps):
        f = i / (steps - 1) if steps > 1 else 0
        
        # Spherical linear interpolation (slerp)
        a = math.sin((1 - f) * d) / math.sin(d)
        b = math.sin(f * d) / math.sin(d)
        
        x = a * math.cos(lat1) * math.cos(lon1) + b * math.cos(lat2) * math.cos(lon2)
        y = a * math.cos(lat1) * math.sin(lon1) + b * math.cos(lat2) * math.sin(lon2)
        z = a * math.sin(lat1) + b * math.sin(lat2)
        
        # Convert back to lat/lon
        lat = math.atan2(z, math.sqrt(x**2 + y**2))
        lon = math.atan2(y, x)
        
        interpolated.append((math.degrees(lat), math.degrees(lon)))
    
    return interpolated

def add_interpolated_frames(frames, year_positions, interpolation_steps=5):
    """
    Add interpolated frames between yearly positions
    """
    years = list(year_positions.keys())
    
    for i in range(len(years)):
        year = years[i]
        lat, lon = year_positions[year]
        
        # Add the main frame for this year
        frames.append(go.Frame(
            data=[go.Scattergeo(
                lat=[lat], 
                lon=[lon],
                mode="markers", 
                marker=dict(size=12, color="red", symbol="circle")
            )],
            name=f"{year}",
            layout=go.Layout(
                annotations=[dict(
                    text=str(year),
                    x=0.5, y=0.05,
                    xref="paper", yref="paper",
                    showarrow=False,
                    font=dict(size=28, color="black", family="Arial Black"),
                    bgcolor="rgba(255,255,255,0.8)",
                    bordercolor="black",
                    borderwidth=1
                )]
            )
        ))
        
        # Add interpolated frames to next year (if not the last year)
        if i < len(years) - 1:
            next_year = years[i + 1]
            next_lat, next_lon = year_positions[next_year]
            
            # Get interpolated positions
            interpolated = interpolate_positions(lat, lon, next_lat, next_lon, interpolation_steps)
            
            for j, (interp_lat, interp_lon) in enumerate(interpolated[1:]):  # Skip first point (same as current)
                frames.append(go.Frame(
                    data=[go.Scattergeo(
                        lat=[interp_lat], 
                        lon=[interp_lon],
                        mode="markers", 
                        marker=dict(size=12, color="red", symbol="circle")  # Keep same color
                    )],
                    name=f"{year}_interp_{j}",
                ))

def compute_center_of_gdp(df):
    center_of_gdp_over_years = {}
    for year in YEARS:
        gdp_data = df.copy()
        gdp_data[year] = gdp_data[year].astype(str).str.replace(',', '')
        gdp_data[year] = pd.to_numeric(gdp_data[year], errors='coerce')
        gdp_data = gdp_data.dropna(subset=[year])
        X, Y, Z = 0, 0, 0
        for _, row in gdp_data.iterrows():
            if row["Country"] in ignore_countries:
                continue
            
            # Convert to point of unit sphere
            lat_rad = math.radians(country_coords[row["Country"]]["Latitude"])
            lon_rad = math.radians(country_coords[row["Country"]]["Longitude"])
            x = math.cos(lat_rad) * math.cos(lon_rad)
            y = math.cos(lat_rad) * math.sin(lon_rad)
            z = math.sin(lat_rad)
            # Apply weighted vector
            X += x * row[year]
            Y += y * row[year]
            Z += z * row[year]
        
        # Normalize to unit sphere
        lon_avg = math.atan2(Y, X)
        hyp = math.sqrt(X**2 + Y**2)
        lat_avg = math.atan2(Z, hyp)

        center_of_gdp_over_years[year] = [math.degrees(lat_avg), math.degrees(lon_avg)]
    return center_of_gdp_over_years

def main():
    # Get WEO data
    df = pd.read_excel(GDP_DATA)
    """
    General Algorithm:
    Calculate the central point of GDP in the world
    Already have weighted GDP / PPP by country
    So use that to apply a weighting to that countries coordinates.
    """
    filtered_df = df[df["WEO Subject Code"] == GraphObject.GDP.value]
    gdp_center_of_mass = compute_center_of_gdp(filtered_df)
    frames = []
    add_interpolated_frames(frames, gdp_center_of_mass, 10)
    initial_lat, initial_lon = gdp_center_of_mass[YEARS[0]]

    fig = go.Figure(
        data=[go.Scattergeo(lat=[initial_lat], lon=[initial_lon],
                            mode="markers", marker=dict(size=12, color="red"))],
        frames=frames
    )

    fig.update_layout(
        title=dict(
            text="Center of World GDP Over Time",
            x=0.5,
            font=dict(size=20)
        ),
        geo=dict(
            projection=dict(
                type="orthographic",
                rotation=dict(lon=initial_lon, lat=initial_lat),  # Better initial view centered on world
                scale=1.3  # Larger scale to fill more screen
            ),
            showland=True,
            landcolor="lightgray",
            showocean=True,
            oceancolor="lightblue",
            showlakes=True,
            lakecolor="lightblue",
            showcountries=True,
            countrycolor="white",
            # Remove margin to maximize globe size
            domain=dict(x=[0, 1], y=[0, 1])
        ),
        uirevision="geo_fixed",
        updatemenus=[{
            "type": "buttons",
            "showactive": False,
            "x": 0.1,
            "y": 0.9,
            "buttons": [
                {
                    "label": "▶ Play",
                    "method": "animate",
                    "args": [None, {
                        "frame": {"duration": 100, "redraw": True},
                        "fromcurrent": True,
                        "transition": {"duration": 75, "easing": "cubic-in-out"}
                    }]
                },
                {
                    "label": "⏸ Pause",
                    "method": "animate",
                    "args": [[None], {
                        "frame": {"duration": 0, "redraw": False},
                        "mode": "immediate",
                        "transition": {"duration": 0}
                    }]
                },
                {
                    "label": "⏮ Reset",
                    "method": "animate",
                    "args": [[frames[0].name], {
                        "frame": {"duration": 0, "redraw": True},
                        "mode": "immediate",
                        "transition": {"duration": 0}
                    }]
                }
            ]
        }],
        # Disable zoom and pan interactions to maintain fixed scale
        dragmode=False,
        width=900,
        height=700,
        margin=dict(l=10, r=10, t=60, b=60)  # Minimal margins for larger globe
    )
    
    # Add slider for manual control
    fig.update_layout(
        sliders=[{
            "steps": [
                {
                    "args": [[frame.name], {
                        "frame": {"duration": 0, "redraw": True},
                        "mode": "immediate",
                        "transition": {"duration": 0}
                    }],
                    "label": frame.name.split('_')[0],  # Show only year for main frames
                    "method": "animate"
                }
                for frame in frames if '_interp_' not in frame.name  # Only show year frames in slider
            ],
            "active": 0,
            "currentvalue": {"prefix": "Year: "},
            "len": 0.8,
            "x": 0.1,
            "y": 0.02
        }]
    )
    fig.show()

if __name__ == "__main__":
    main()
