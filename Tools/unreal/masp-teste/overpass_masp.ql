[out:json][timeout:60];
(
 way(around:320,-23.5614,-46.6559)["building"];
 relation(around:320,-23.5614,-46.6559)["building"];
 way(around:400,-23.5614,-46.6559)["highway"~"primary|secondary|tertiary|residential|trunk|unclassified|living_street|pedestrian"];
 way(around:400,-23.5614,-46.6559)["leisure"="park"];
 relation(around:400,-23.5614,-46.6559)["leisure"="park"];
);
out body geom;
