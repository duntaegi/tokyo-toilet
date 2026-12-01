[out:json][timeout:180];
area["name"="東京都"]["admin_level"="4"]->.tk;
rel(area.tk)["boundary"="administrative"]["admin_level"="7"]["name"~"区$"];
map_to_area->.w;
(
  nwr["amenity"="toilets"](area.w);
  nwr["shop"="convenience"](area.w);
  nwr["shop"="supermarket"](area.w);
  node["railway"="station"](area.w);
  nwr["amenity"="townhall"](area.w);
  nwr["office"="government"](area.w);
  nwr["amenity"="community_centre"]["name"~"区民|地域センター|出張所"](area.w);
);
out center tags;
