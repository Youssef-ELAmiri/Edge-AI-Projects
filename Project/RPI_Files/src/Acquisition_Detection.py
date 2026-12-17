
from pathlib import Path
import cv2
from ultralytics import YOLO

class Inferencer:

    
    def __init__(self,Model_Path,Stream_Path):
        self.frame = 0
        self.result = 0
        self.model = YOLO(Model_Path)
        self.Stream_Path = Stream_Path
        if(not Path(Stream_Path).exists()):
            raise RuntimeError("Video do not exist !")
    

    def Acquire(self):
        self.cap = cv2.VideoCapture(self.Stream_Path)
        if not self.cap.isOpened():
            raise RuntimeError(f"Openning Video is Impossible! : {self.Stream_Path}")
        
        self._width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self._height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self._fps_orig = self.cap.get(cv2.CAP_PROP_FPS)
        print(f"Video Properties : {self._width}x{self._height} with {self._fps_orig:.1f} FPS")

        # if cap.isOpened():
        #     ret, frame = cap.read()
        #     self.frame = frame
        return self.cap
    
    def detecte(self,frame,model_engine='onnx',conf_thresh=0.4,imgsize=640,device='cpu'):
        if(model_engine=='onnx'):
            results = self.model.predict(
                source=frame,
                conf=conf_thresh,
                imgsz=imgsize,
                device=device,
                verbose=False
            )
        else:
            results = self.model(
                source=frame,
                conf=conf_thresh,
                imgsz=imgsize,
                device=device,
                verbose=False
            )

        self.result = results[0]
    
    def get_video_info(self):
        infos = (self._height,self._width,self._fps_orig)
        return infos