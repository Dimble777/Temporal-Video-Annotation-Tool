import cv2
import cv2
import os

# Configuration
# ...existing code...
video_path = ('/Users/anish/Desktop/staff u ph/Ndata/ND30.mp4')
# ...existing code...)
output_dir = ('OutPut0.30.mp4')
drawing = False
ix, iy = -1, -1
boxes = []  # [x1, y1, x2, y2, label]
selected_box_idx = None
frame_index = 0 
frame_copy = None

def clamp(val, minv, maxv):
    return max(minv, min(val, maxv))

def draw_boxes(img, boxes, selected_idx):
    for i, box in enumerate(boxes):
        x1, y1, x2, y2, label = box
        color =(255, 153, 255)  # Green for normal
        if i == selected_idx:
            color = (0, 0, 255)  # Red for selected
        cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
        cv2.putText(img, label, (x1 + 4, y1 - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

def mouse_callback(event, x, y, flags, param):
    global ix, iy, drawing, boxes, selected_box_idx

    if event == cv2.EVENT_LBUTTONDOWN:  # Start drawing
        drawing = True
        ix, iy = x, y
        selected_box_idx = None  # Deselect if drawing new box

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        temp = frame_copy.copy()
        cv2.rectangle(temp, (ix, iy), (x, y), (255, 0, 0), 2)
        draw_boxes(temp, boxes, selected_box_idx)
        cv2.imshow("Video", temp)

    elif event == cv2.EVENT_LBUTTONUP:  # Finish drawing
        drawing = False
        x1, y1 = min(ix, x), min(iy, y)
        x2, y2 = max(ix, x), max(iy, y)
        if abs(x2 - x1) > 10 and abs(y2 - y1) > 10:
            label = input("Enter label for this box: ")
            boxes.append([x1, y1, x2, y2, label])

    elif event == cv2.EVENT_RBUTTONDOWN:  # Select existing box
        for i, (x1, y1, x2, y2, label) in enumerate(boxes):
            if x1 <= x <= x2 and y1 <= y <= y2:
                selected_box_idx = i
                break

def adjust_box(key, box, img_w, img_h):
    x1, y1, x2, y2, label = box
    if key == ord('w'): y1 -= 5; y2 -= 5
    if key == ord('s'): y1 += 5; y2 += 5
    if key == ord('a'): x1 -= 5; x2 -= 5
    if key == ord('d'): x1 += 5; x2 += 5
    if key == ord('i'): y2 -= 5
    if key == ord('k'): y2 += 5
    if key == ord('j'): x2 -= 5
    if key == ord('l'): x2 += 5
    x1 = clamp(x1, 0, img_w)
    x2 = clamp(x2, 0, img_w)
    y1 = clamp(y1, 0, img_h)
    y2 = clamp(y2, 0, img_h)
    return [x1, y1, x2, y2, label]

def save_yolo(frame_idx, boxes, w, h):
    os.makedirs(f"{output_dir}/labels", exist_ok=True)
    with open(f"{output_dir}/labels/{frame_idx:06}.txt", "w") as f:
        for x1, y1, x2, y2, label in boxes:
            xc = ((x1 + x2) / 2) / w
            yc = ((y1 + y2) / 2) / h
            bw = abs(x2 - x1) / w
            bh = abs(y2 - y1) / h
            f.write(f"{label} {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}\n")

def save_image(frame_idx, image):
    os.makedirs(f"{output_dir}/images", exist_ok=True)
    cv2.imwrite(f"{output_dir}/images/{frame_idx:06}.jpg", image)

def annotate_video():
    global frame_copy, frame_index, boxes, selected_box_idx

    cap = cv2.VideoCapture(video_path)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    cv2.namedWindow("Video")
    cv2.setMouseCallback("Video", mouse_callback)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_copy = frame.copy()

        while True:
            display = frame.copy()
            draw_boxes(display, boxes, selected_box_idx)
            cv2.imshow("Video", display)

            key = cv2.waitKey(1) & 0xFF

            if key == 27:  # ESC → exit
                save_yolo(frame_index, boxes, width, height)
                save_image(frame_index, display)
                cap.release()
                cv2.destroyAllWindows()
                return

            elif key == ord('n'):  # Next frame
                save_yolo(frame_index, boxes, width, height)
                save_image(frame_index, display)
                frame_index += 1
                break

            elif key == ord('l') and selected_box_idx is not None:
                new_label = input("Enter new label: ")
                boxes[selected_box_idx][4] = new_label

            elif key in [ord('w'), ord('a'), ord('s'), ord('d'),
                         ord('i'), ord('j'), ord('k'), ord('l')]:
                if selected_box_idx is not None:
                    boxes[selected_box_idx] = adjust_box(key, boxes[selected_box_idx], width, height)

            elif key in [255, 127, 8]:  # DEL key only deletes
                if selected_box_idx is not None:
                    del boxes[selected_box_idx]
                    selected_box_idx = None

        boxes = boxes.copy()  # persist next frame

    cap.release()
    cv2.destroyAllWindows()

annotate_video()
