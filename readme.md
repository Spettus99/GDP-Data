# Global GDP Center Visualization

An interactive 3D globe visualization that tracks the movement of the world's economic center of gravity over time from 1980 to 2024.

![Demo](./assets/GDP.gif)

## Overview

This project calculates and visualizes the "center of mass" of global GDP by weighting each country's geographic coordinates by their economic output. The result is a smooth animation showing how the world's economic center has shifted over the past four decades.

## Features

- **Smooth 3D Globe Animation**: Interactive orthographic projection with seamless transitions
- **Spherical Interpolation**: Uses great circle paths for realistic movement between yearly positions
- **Stable Visualization**: Fixed zoom and projection to prevent disorienting view changes
- **Interactive Controls**: Play/pause/reset buttons and year slider for manual navigation
- **High-Quality Rendering**: Optimized for smooth playback with configurable frame rates

## Data Sources

The visualization requires two data files:

1. **GDP Data** (`cleaned_output.xlsx`): World Economic Outlook (WEO) data containing GDP metrics by country and year
   - Expected columns: Country names, years (1980-2024), WEO Subject Codes
   - Supported GDP codes: "LP" (GDP per capita), "PPPSH" (PPP), "NGDPD" (Nominal GDP)

2. **Country Coordinates** (`country-cords.csv`): Geographic coordinates for each country
   - Required columns: `Country`, `Latitude (average)`, `Longitude (average)`

## Mathematical Approach

### Center of Mass Calculation

The economic center is calculated using weighted vector averaging on a unit sphere:

1. **Convert coordinates to 3D Cartesian**: Each country's lat/lon becomes a point on a unit sphere
2. **Apply GDP weighting**: Scale each position vector by the country's GDP
3. **Sum weighted vectors**: Add all weighted position vectors
4. **Normalize result**: Convert back to lat/lon coordinates

```python
# Simplified calculation
X = Σ(GDP_i * cos(lat_i) * cos(lon_i))
Y = Σ(GDP_i * cos(lat_i) * sin(lon_i)) 
Z = Σ(GDP_i * sin(lat_i))

center_lat = atan2(Z, √(X² + Y²))
center_lon = atan2(Y, X)
```

### Smooth Interpolation

Uses spherical linear interpolation (SLERP) to create smooth transitions:

- **Great circle paths**: Movement follows the shortest path on Earth's surface
- **Configurable steps**: Adjustable number of interpolation frames between years
- **Mathematically accurate**: Proper spherical geometry prevents unrealistic motion

## File Structure

```
project/
├── gdp_visualization.py      # Main visualization script
├── cleaned_output.xlsx       # GDP data (WEO format)
├── country-cords.csv        # Country coordinate data
├── README.md                # This file
└── animation.gif            # Example output
```

### Changing GDP Metrics
Modify `valid_codes[0]` to use different economic indicators:
- `"LP"`: GDP per capita (current prices)
- `"PPPSH"`: GDP based on purchasing power parity 
- `"NGDPD"`: Nominal GDP in current U.S. dollars
