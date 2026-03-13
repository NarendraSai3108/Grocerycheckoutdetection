from ultralytics import YOLO
from collections import Counter

class GroceryDetector:

    def __init__(self):

        self.model = YOLO("yolov8n.pt")

        # Allowed demo items
        self.allowed_items = [
            "banana",
            "apple",
            "carrot",
            "cell phone",
            "bottle",
            "cup",
            "laptop",
            "mouse",
            "keyboard",
            "book"
        ]

    def detect(self, frame):

        results = self.model(frame, conf=0.6, iou=0.5)

        detected_items = []

        for r in results:

            boxes = r.boxes

            for box in boxes:

                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                label = self.model.names[class_id]

                # Only allow selected items
                if label in self.allowed_items and confidence > 0.65:
                    detected_items.append(label)

        item_counts = Counter(detected_items)

        return item_counts, results[0].plot()