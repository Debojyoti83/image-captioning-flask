import torch
import torchvision.transforms as T
from torchvision.models.detection import maskrcnn_resnet50_fpn, MaskRCNN_ResNet50_FPN_Weights
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import numpy as np
import cv2

class MLModelService:
    def __init__(self):
        print("--- Initializing ML Service ---")
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"--- Using device: {self.device} ---")
        self.seg_model = self._load_segmentation_model()
        self.cap_proc, self.cap_model = self._load_caption_model()
        print("--- ML Models loaded successfully ---")

    def _load_segmentation_model(self):
        print("Loading segmentation model (Mask R-CNN)...")
        weights = MaskRCNN_ResNet50_FPN_Weights.DEFAULT
        model = maskrcnn_resnet50_fpn(weights=weights)
        model.to(self.device)
        model.eval()
        return model

    def _load_caption_model(self):
        print("Loading captioning model (Salesforce BLIP)...")
        processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
        model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
        model.to(self.device)
        model.eval()
        return processor, model

    def process_image(self, pil_img: Image.Image, score_thresh=0.5, max_caption_length=30):
        transform = T.Compose([T.ToTensor()])
        img_tensor = transform(pil_img).to(self.device)
        
        with torch.no_grad():
            outputs = self.seg_model([img_tensor])[0]
        
        scores = outputs['scores'].cpu().numpy()
        selected = scores >= score_thresh
        masks_tensor = outputs['masks'][selected].cpu().numpy()
        bool_masks = [m[0] > 0.5 for m in masks_tensor]

        if bool_masks:
            segmented_image = self._overlay_masks(pil_img, bool_masks)
        else:
            segmented_image = pil_img

        with torch.no_grad():
            inputs = self.cap_proc(images=pil_img, return_tensors='pt').to(self.device)
            out = self.cap_model.generate(**inputs, max_length=max_caption_length)
        
        caption = self.cap_proc.decode(out[0], skip_special_tokens=True)
        return segmented_image, caption

    def _overlay_masks(self, pil_img: Image.Image, masks, alpha=0.4):
        img = np.array(pil_img.convert('RGBA')).astype(np.uint8)
        overlay = img.copy()
        for mask in masks:
            color = np.random.randint(0, 255, size=(3,), dtype=np.uint8)
            color_layer = np.zeros_like(overlay)
            color_layer[..., :3] = color
            mask_resized = cv2.resize(mask.astype(np.uint8), (img.shape[1], img.shape[0])).astype(bool)
            overlay[mask_resized] = cv2.addWeighted(img[mask_resized], 1 - alpha, color_layer[mask_resized], alpha, 0)[..., :4]
        return Image.fromarray(overlay)

ml_service = MLModelService()

