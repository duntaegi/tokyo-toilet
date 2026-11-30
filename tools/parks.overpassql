[out:json][timeout:240];
area["name"="東京都"]["admin_level"="4"]->.tk;
rel(area.tk)["boundary"="administrative"]["admin_level"="7"]["name"~"区$"];
map_to_area->.w;
(
  way["leisure"~"^(park|garden|playground|nature_reserve)$"]["name"](area.w);
  relation["leisure"~"^(park|garden|nature_reserve)$"]["name"](area.w);
);
out geom tags;
