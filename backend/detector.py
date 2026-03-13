from ultralytics import YOLO
from collections import Counter
import numpy as np
import time


class GroceryDetector:
    def __init__(self):
        self.model = YOLO("yolov8n.pt")
        self.allowed_items = [
            "banana", "apple", "carrot", "orange", "broccoli", "bottle",
            "cup", "cell phone", "laptop", "book"
        ]
        self.last_detected = {}  # Track per-frame detections

    def detect(self, frame):
        results = self.model(frame, conf=0.5, iou=0.5, verbose=False)
        annotated_frame = results[0].plot()

        # FIXED: Get unique objects as dict directly
        current_frame_items = self._get_unique_objects(results)

        # Only return NEW objects not detected in previous frame
        new_items = Counter()
        for item, _ in current_frame_items.items():
            if item not in self.last_detected:
                new_items[item] += 1

        # FIXED: Store as dict {item: count}
        self.last_detected = current_frame_items
        return new_items, annotated_frame

    def _get_unique_objects(self, results):
        """Spatial clustering - returns dict {item: count}"""
        item_locations = {}

        for r in results:
            if r.boxes is not None:
                for box in r.boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    label = self.model.names[class_id]

                    if label in self.allowed_items and confidence > 0.5:
                        # Get center of bounding box
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        center = (int((x1 + x2) / 2), int((y1 + y2) / 2))

                        # Cluster by distance (100px)
                        is_new = True
                        for existing_center in item_locations.get(label, []):
                            if np.linalg.norm(np.array(center) - np.array(existing_center)) < 100:
                                is_new = False
                                break

                        if is_new:
                            item_locations.setdefault(label, []).append(center)

        # Convert to {item: count}
        return {item: len(locations) for item, locations in item_locations.items()}

    def reset(self):
        self.last_detected = {}
