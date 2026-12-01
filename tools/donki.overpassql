[out:json][timeout:120];
area["name"="東京都"]["admin_level"="4"]->.tk;
rel(area.tk)["boundary"="administrative"]["admin_level"="7"]["name"~"区$"];
map_to_area->.w;
(
  nwr["shop"]["name"~"ドン・キホーテ|ドンキ|Don Quijote",i](area.w);
  nwr["shop"]["brand"~"ドン・キホーテ|Don Quijote",i](area.w);
);
out center tags;
