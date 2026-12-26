"""NourishOS national suitability analysis: rank top U.S. metro cities and map suitability.

Prototype methodology using USDA Food Environment Atlas (county-level, public aggregate data).
Composite = need (food access gap + poverty) + regional agricultural capacity + affordability proxy.
"""
import pandas as pd
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import json

# --- Load USDA Food Environment Atlas (long format) ---
df = pd.read_csv("/tmp/fea/StateAndCountyData.csv", encoding="utf-8-sig")
VARS = {
    "PCT_LACCESS_LOWI19": "lowin_lowaccess_pct",
    "PCT_LACCESS_POP19": "lowaccess_pct",
    "POVRATE21": "poverty_rate",
    "MEDHHINC21": "medhhinc",
    "PC_DIRSALES17": "dirsales_pc",
    "PCT_LOCLFARM17": "direct_farmshare",
    "FMRKTPTH18": "fmrkt_pth",
    "FOODINSEC_21_23": "foodinsec",
}
sub = df[df["Variable_Code"].isin(VARS.keys())]
wide = sub.pivot_table(index=["FIPS", "State", "County"], columns="Variable_Code",
                       values="Value", aggfunc="first").reset_index()
wide = wide.rename(columns={k: v for k, v in VARS.items() if k in wide.columns})
wide["FIPS"] = wide["FIPS"].astype("Int64").astype(str).str.zfill(5)

# counties only (5-digit FIPS, exclude state rows where County is empty)
counties = wide[wide["County"].notna() & (wide["County"] != "")].copy()
print("county rows:", len(counties))

# --- Geometries ---
gdf = gpd.read_file("/tmp/counties/cb_2023_us_county_500k.shp")
gdf["GEOID"] = gdf["GEOID"].astype(str).str.zfill(5)
g = gdf.merge(counties, left_on="GEOID", right_on="FIPS", how="left")
conus = g[~g["STATEFP"].isin(["02", "15", "72", "66", "60", "69", "78"])].copy()

for c in ["lowin_lowaccess_pct", "poverty_rate", "medhhinc", "dirsales_pc", "direct_farmshare", "fmrkt_pth"]:
    conus[c] = pd.to_numeric(conus[c], errors="coerce")
    conus.loc[conus[c] < 0, c] = np.nan  # USDA uses negative sentinels (-9999, -8888) for missing data

# --- Regional agriculture capacity: mean of counties within 100 miles of centroid ---
proj = conus.to_crs("EPSG:5070")
centroids = proj.geometry.centroid
coords = np.column_stack([centroids.x.values, centroids.y.values])

def percentile(s):
    return s.rank(pct=True)

dirsales = conus["dirsales_pc"].where(conus["dirsales_pc"] >= 0).values
farmshare = conus["direct_farmshare"].where(conus["direct_farmshare"] >= 0).values
REGIONAL = []
R = 160934  # 100 miles in meters
for i in range(len(coords)):
    d = np.hypot(coords[:, 0] - coords[i, 0], coords[:, 1] - coords[i, 1])
    mask = d <= R
    REGIONAL.append((np.nanmean(dirsales[mask]) if np.isfinite(dirsales[mask]).any() else np.nan,
                     np.nanmean(farmshare[mask]) if np.isfinite(farmshare[mask]).any() else np.nan))
reg = pd.DataFrame(REGIONAL, columns=["reg_dirsales", "reg_farmshare"])
conus["reg_dirsales"] = reg["reg_dirsales"].values
conus["reg_farmshare"] = reg["reg_farmshare"].values

# --- Composite score (percentile blend, all 0-1) ---
need = 0.5 * percentile(conus["lowin_lowaccess_pct"].fillna(conus["lowin_lowaccess_pct"].median())) + \
       0.5 * percentile(conus["poverty_rate"].fillna(conus["poverty_rate"].median()))
rd = conus["reg_dirsales"].fillna(conus["reg_dirsales"].median())
rf = conus["reg_farmshare"].fillna(conus["reg_farmshare"].median())
ag = 0.5 * percentile(rd) + 0.3 * percentile(rf) + \
     0.2 * percentile(conus["fmrkt_pth"].fillna(0))
afford = percentile(-conus["medhhinc"].fillna(conus["medhhinc"].median()))  # cheaper ~ lower incomes/costs proxy
conus["score"] = (0.45 * need + 0.35 * ag + 0.20 * afford).round(4)

conus.to_file("/tmp/nourishos_county_scores.geojson", driver="GeoJSON")

# --- Rank principal counties of major metro cities ---
metros = {
    "New York, NY": "36061", "Los Angeles, CA": "06037", "Chicago, IL": "17031",
    "Houston, TX": "48201", "Phoenix, AZ": "04013", "Philadelphia, PA": "42101",
    "San Antonio, TX": "48029", "San Diego, CA": "06073", "Dallas, TX": "48113",
    "San Jose, CA": "06085", "Austin, TX": "48453", "Jacksonville, FL": "12031",
    "Fort Worth, TX": "48439", "Columbus, OH": "39049", "Charlotte, NC": "37119",
    "San Francisco, CA": "06075", "Indianapolis, IN": "18097", "Seattle, WA": "53033",
    "Denver, CO": "08031", "Washington, DC": "11001", "Boston, MA": "25025",
    "Nashville, TN": "47037", "Oklahoma City, OK": "40109", "Portland, OR": "41051",
    "Las Vegas, NV": "32003", "Memphis, TN": "47157", "Louisville, KY": "21111",
    "Baltimore, MD": "24510", "Milwaukee, WI": "55079", "Albuquerque, NM": "35001",
    "Tucson, AZ": "04019", "Fresno, CA": "06019", "Sacramento, CA": "06067",
    "Kansas City, MO": "29095", "Atlanta, GA": "13121", "Omaha, NE": "31055",
    "Raleigh, NC": "37183", "Miami, FL": "12086", "Minneapolis, MN": "27053",
    "Cleveland, OH": "39035", "New Orleans, LA": "22071", "Tampa, FL": "12057",
    "Orlando, FL": "12095", "St. Louis, MO": "29510", "Detroit, MI": "26163",
    "Pittsburgh, PA": "42003", "Cincinnati, OH": "39061", "Des Moines, IA": "19153",
    "Salt Lake City, UT": "49035", "Boise, ID": "16001", "Madison, WI": "55025",
    "Grand Rapids, MI": "26081", "Tulsa, OK": "40143", "Birmingham, AL": "01073",
    "Buffalo, NY": "36029", "Rochester, NY": "36055", "Providence, RI": "44007",
    "Hartford, CT": "09003", "Richmond, VA": "51760", "Columbia, SC": "45079",
    "Little Rock, AR": "05119", "Jackson, MS": "28049", "Baton Rouge, LA": "22033",
    "Charleston, SC": "45019", "Greensboro, NC": "37081", "Wichita, KS": "20173",
    "Gainesville, FL": "12001", "Tallahassee, FL": "12073", "Fort Collins, CO": "08069",
    "Burlington, VT": "50007", "Portland, ME": "23005", "Eugene, OR": "41039",
}
rows = []
for city, fips in metros.items():
    r = conus[conus["GEOID"] == fips]
    if len(r) == 0:
        print(f"dropping {city}: county FIPS {fips} absent from 2023 Census boundaries")
        continue
    r = r.iloc[0]
    rows.append({
        "city": city, "fips": fips, "score": float(r["score"]),
        "lowin_lowaccess_pct": float(r["lowin_lowaccess_pct"]) if pd.notna(r["lowin_lowaccess_pct"]) else None,
        "poverty_rate": float(r["poverty_rate"]) if pd.notna(r["poverty_rate"]) else None,
        "medhhinc": float(r["medhhinc"]) if pd.notna(r["medhhinc"]) else None,
        "reg_dirsales": float(r["reg_dirsales"]),
        "reg_farmshare": float(r["reg_farmshare"]),
        "fmrkt_pth": float(r["fmrkt_pth"]) if pd.notna(r["fmrkt_pth"]) else None,
    })
rank = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
rank.index = rank.index + 1
rank.to_csv("/tmp/nourishos_city_ranking.csv", index_label="rank")
print(rank.head(12).to_string())
print("\nMiami-Dade row:")
print(rank[rank["fips"] == "12086"].to_string())

# --- National map ---
fig, ax = plt.subplots(figsize=(20, 13))
conus.plot(column="score", cmap="RdYlGn", linewidth=0.05, edgecolor="gray",
           legend=True, ax=ax, vmin=0, vmax=1,
           legend_kwds={"label": "NourishOS suitability score (prototype composite, percentile 0-1)",
                        "orientation": "horizontal", "shrink": 0.5, "pad": 0.01})
ax.set_axis_off()
top10 = rank.head(10)
top_fips = set(top10["fips"])
sel = conus[conus["GEOID"].isin(top_fips)]
cent = sel.to_crs("EPSG:5070").geometry.centroid.to_crs(conus.crs)
city_by_fips = dict(zip(rank["fips"], rank["city"]))
ranknum = {f: i+1 for i, f in enumerate(rank["fips"])}
label_offsets = {"51760": (8, 10), "28049": (-60, -18), "24510": (8, 14), "22071": (8, -16),
                 "42101": (10, 22), "26163": (-10, 18), "29510": (-70, 8), "45079": (8, -20),
                 "06019": (8, 8), "22033": (-70, -22)}
for (_, row), c in zip(sel.iterrows(), cent):
    name = city_by_fips.get(row["GEOID"], row["NAME"])
    label = f"{ranknum.get(row['GEOID'],'?')}. {name}"
    off = label_offsets.get(row["GEOID"], (8, 8))
    ax.annotate(label, xy=(c.x, c.y), fontsize=10, fontweight="bold", color="black",
                xytext=off, textcoords="offset points",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.85, ec="navy"))
    ax.plot(c.x, c.y, marker="*", markersize=16, color="navy", markeredgecolor="white", markeredgewidth=0.8)
# Miami-Dade marker for comparison
md = conus[conus["GEOID"] == "12086"]
if len(md):
    mc = md.to_crs("EPSG:5070").geometry.centroid.to_crs(conus.crs).iloc[0]
    ax.plot(mc.x, mc.y, marker="D", markersize=10, color="purple", markeredgecolor="white")
    ax.annotate("Miami-Dade (baseline)", xy=(mc.x, mc.y), fontsize=9, color="purple",
                xytext=(8, -14), textcoords="offset points", fontweight="bold")
ax.set_title("NourishOS U.S. national suitability map — county composite of food-access need, "
             "regional agricultural capacity, and affordability\nUSDA Food Environment Atlas; "
             "prototype methodology, not a validated policy index", fontsize=15)
star = Line2D([], [], marker="*", color="navy", markersize=14, linestyle="None", label="Top-10 metro")
dia = Line2D([], [], marker="D", color="purple", markersize=10, linestyle="None", label="Miami-Dade baseline")
ax.legend(handles=[star, dia], loc="lower left", fontsize=11)
plt.tight_layout()
plt.savefig("/tmp/nourishos_us_suitability_map.png", dpi=150, bbox_inches="tight")
print("saved map")
with open("/tmp/nourishos_top10.json", "w") as f:
    json.dump(top10.to_dict(orient="records"), f, indent=2)
