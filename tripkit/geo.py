"""Projection shared by every step: lon/lat -> local UTM metres -> overview "world pixels".

The page draws every layer (raster overview, day crops, vector roads, pins) in one
world-pixel space, so all steps must use exactly this projection.
"""
import json
from pyproj import Transformer


def utm_epsg(lon, lat):
    zone = int((lon + 180) // 6) + 1
    return (32600 if lat >= 0 else 32700) + zone


class Proj:
    def __init__(self, bbox, wpx=6000, epsg=None):
        W0, S0, E0, N0 = bbox
        self.bbox = list(bbox)
        self.epsg = epsg or utm_epsg((W0 + E0) / 2, (S0 + N0) / 2)
        self.tf = Transformer.from_crs(4326, self.epsg, always_xy=True)
        X0, Y0 = self.tf.transform(W0, S0)
        X1, _ = self.tf.transform(E0, S0)
        _, Y1 = self.tf.transform(W0, N0)
        # inner rectangle of the slightly skewed UTM quad
        X0 = max(X0, self.tf.transform(W0, N0)[0]); X1 = min(X1, self.tf.transform(E0, N0)[0])
        self.X0, self.X1, self.Y0, self.Y1 = X0, X1, Y0, Y1
        self.WPX = wpx
        self.HPX = round(wpx * (Y1 - Y0) / (X1 - X0))

    # metres <-> world px
    def m2w(self, x, y):
        return [round((x - self.X0) / (self.X1 - self.X0) * self.WPX, 1), round((self.Y1 - y) / (self.Y1 - self.Y0) * self.HPX, 1)]

    def m2w_raw(self, x, y):
        return ((x - self.X0) * self.WPX / (self.X1 - self.X0), (self.Y1 - y) * self.HPX / (self.Y1 - self.Y0))

    def w2m(self, wx, wy):
        return (self.X0 + wx / (self.WPX / (self.X1 - self.X0)), self.Y1 - wy / (self.HPX / (self.Y1 - self.Y0)))

    def ll2m(self, lon, lat):
        return self.tf.transform(lon, lat)

    def ll2w(self, lon, lat):
        return self.m2w(*self.tf.transform(lon, lat))

    @property
    def px_per_m(self):
        return round(self.WPX / (self.X1 - self.X0), 5)

    def to_json(self, path):
        json.dump({"bbox": self.bbox, "epsg": self.epsg, "WPX": self.WPX}, open(path, "w", encoding="utf-8"))

    @classmethod
    def from_json(cls, path):
        d = json.load(open(path, encoding="utf-8"))
        return cls(d["bbox"], d["WPX"], d["epsg"])
