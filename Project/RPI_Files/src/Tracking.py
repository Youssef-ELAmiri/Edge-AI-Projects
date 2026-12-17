import supervision as sv

class Tracker:

    def __init__(self,act_th,lost_buf,min_match):
        self.tracker = sv.ByteTrack(
            track_activation_threshold=act_th,
            lost_track_buffer=lost_buf,
            minimum_matching_threshold=min_match
        )
    
    def track(self,result):
        self.detections = sv.Detections.from_ultralytics(result)
        self.detections = self.tracker.update_with_detections(self.detections)
        

