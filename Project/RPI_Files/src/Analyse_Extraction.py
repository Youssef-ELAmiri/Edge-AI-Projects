import cv2
import supervision as sv
import numpy as np
from collections import deque,defaultdict


class Extracter:

    def __init__(self,counting_line,speed_line,distanceXY,frame_info,FPS=10):
        self.detections = 0
        self.counting_line = counting_line
        self.speed_line  = speed_line
        self.real_dist = distanceXY
        h = frame_info[0]
        w = frame_info[1]
        f = frame_info[2]
        zone_points = zone_points = np.array([(pt[0] * w, pt[1] * h) for pt in [counting_line[0], counting_line[1], speed_line[1], speed_line[0]]])
        self.zone = sv.PolygonZone(zone_points.astype(np.int16))

        src_pts = np.float32(zone_points)
        dst_pts = np.float32(
            [
                [0, 0],
                [self.real_dist[1],0],
                [self.real_dist[1], self.real_dist[0]],
                [0, self.real_dist[0]],
            ]
        )
        self.mat_homo = cv2.getPerspectiveTransform(src_pts, dst_pts)
        self.fps = FPS
        self.trajectories = defaultdict(lambda: deque(maxlen=max(5, int(self.fps))))
        self.speeds = {}

    
    def _pixels_to_meters(self, points: np.ndarray) -> np.ndarray:
        if len(points) == 0:
            return np.empty((0, 2))
        pts = points.astype(np.float32).reshape(-1, 1, 2)
        return cv2.perspectiveTransform(pts, self.mat_homo).reshape(-1, 2)

    def counting(self,detections):
        self.detections = detections
        existing_in_zone = self.zone.trigger(self.detections)
        self.objects_in_zone = int(np.sum(existing_in_zone))
        self.density = self.objects_in_zone / (self.real_dist[0] * self.real_dist[1])
    
    def speed_calc(self,detections,frame_index):
        
        if detections.tracker_id is not None and len(detections) > 0:
            anchors_px = detections.get_anchors_coordinates(anchor=sv.Position.BOTTOM_CENTER)
            anchors_m = self._pixels_to_meters(anchors_px)

            for tid, pos_m in zip(detections.tracker_id, anchors_m):
                self.trajectories[tid].append((pos_m[0], pos_m[1], frame_index))

                if len(self.trajectories[tid]) >= 2:
                    p_start = self.trajectories[tid][0]
                    p_end = self.trajectories[tid][-1]

                    distance_m = np.sqrt(
                        (p_end[0] - p_start[0]) ** 2
                        + (p_end[1] - p_start[1]) ** 2
                    )
                    delta_frames = p_end[2] - p_start[2]

                    if delta_frames > 0:
                        speed_mps = distance_m / (delta_frames / self.fps)
                        self.speeds[tid] = int(speed_mps * 3.6)  # Conversion km/h
                    else:
                        self.speeds[tid] = 0
                else:
                    self.speeds[tid] = 0

