import cv2
import numpy as np
from PIL import Image
import imagehash
import os
from typing import Dict, Tuple

class ImageAnalyzer:
    def __init__(self):
        self.known_hashes = set()
        self.hash_database_path = 'data/image_hashes.txt'
        self.load_hash_database()
    
    def load_hash_database(self):
        """Load known image hashes from database"""
        if os.path.exists(self.hash_database_path):
            with open(self.hash_database_path, 'r') as f:
                self.known_hashes = set(line.strip() for line in f)
    
    def save_hash(self, image_hash: str):
        """Save new image hash to database"""
        os.makedirs(os.path.dirname(self.hash_database_path), exist_ok=True)
        with open(self.hash_database_path, 'a') as f:
            f.write(f"{image_hash}\n")
        self.known_hashes.add(image_hash)
    
    def check_image_reuse(self, image_path: str) -> Tuple[bool, str]:
        """Check if image has been used before"""
        try:
            img = Image.open(image_path)
            img_hash = str(imagehash.average_hash(img))
            
            # Check if hash exists in database
            is_reused = img_hash in self.known_hashes
            
            # Save hash if new
            if not is_reused:
                self.save_hash(img_hash)
            
            return is_reused, img_hash
        except Exception as e:
            print(f"Error checking image reuse: {e}")
            return False, ""
    
    def detect_manipulation(self, image_path: str) -> Dict:
        """Detect if image has been manipulated"""
        try:
            img = cv2.imread(image_path)
            
            # Check for JPEG compression artifacts (ELA - Error Level Analysis)
            ela_score = self._calculate_ela_score(image_path)
            
            # Check for cloning/copy-paste
            clone_detected = self._detect_cloning(img)
            
            # Check metadata inconsistencies
            metadata_suspicious = self._check_metadata(image_path)
            
            manipulation_detected = (
                ela_score > 0.6 or 
                clone_detected or 
                metadata_suspicious
            )
            
            return {
                'manipulation_detected': manipulation_detected,
                'ela_score': round(ela_score, 3),
                'clone_detected': clone_detected,
                'metadata_suspicious': metadata_suspicious
            }
        except Exception as e:
            print(f"Error detecting manipulation: {e}")
            return {
                'manipulation_detected': False,
                'ela_score': 0.0,
                'clone_detected': False,
                'metadata_suspicious': False
            }
    
    def _calculate_ela_score(self, image_path: str) -> float:
        """Calculate Error Level Analysis score"""
        try:
            # Open original image
            original = Image.open(image_path)
            
            # Save with known quality
            temp_path = image_path + '_temp.jpg'
            original.save(temp_path, 'JPEG', quality=90)
            
            # Load both images
            img1 = cv2.imread(image_path)
            img2 = cv2.imread(temp_path)
            
            # Calculate difference
            diff = cv2.absdiff(img1, img2)
            diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
            
            # Calculate score (normalized)
            score = np.mean(diff_gray) / 255.0
            
            # Clean up
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            return score
        except Exception as e:
            print(f"Error calculating ELA: {e}")
            return 0.0
    
    def _detect_cloning(self, img: np.ndarray) -> bool:
        """Detect cloning/copy-paste using feature matching"""
        try:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Use ORB detector
            orb = cv2.ORB_create(nfeatures=500)
            keypoints, descriptors = orb.detectAndCompute(gray, None)
            
            if descriptors is None or len(keypoints) < 10:
                return False
            
            # Use BFMatcher to find similar regions
            bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
            matches = bf.knnMatch(descriptors, descriptors, k=2)
            
            # Count good matches (excluding self-matches)
            good_matches = 0
            for match_pair in matches:
                if len(match_pair) == 2:
                    m, n = match_pair
                    if m.distance < 0.7 * n.distance and m.queryIdx != m.trainIdx:
                        # Check if keypoints are far apart (cloning)
                        pt1 = keypoints[m.queryIdx].pt
                        pt2 = keypoints[m.trainIdx].pt
                        distance = np.sqrt((pt1[0]-pt2[0])**2 + (pt1[1]-pt2[1])**2)
                        if distance > 50:  # Points are far apart
                            good_matches += 1
            
            # If too many similar regions exist far apart, likely cloned
            return good_matches > 20
        except Exception as e:
            print(f"Error detecting cloning: {e}")
            return False
    
    def _check_metadata(self, image_path: str) -> bool:
        """Check for metadata inconsistencies"""
        try:
            img = Image.open(image_path)
            
            # Check if EXIF data exists
            exif = img._getexif()
            
            # Images without metadata are suspicious
            if exif is None or len(exif) < 5:
                return True
            
            return False
        except Exception:
            return False
    
    def analyze_damage_severity(self, image_path: str) -> int:
        """Analyze damage severity from image (1-10 scale)"""
        try:
            img = cv2.imread(image_path)
            
            # Convert to HSV for better damage detection
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # Detect dark/damaged areas
            lower_damage = np.array([0, 0, 0])
            upper_damage = np.array([180, 255, 100])
            mask = cv2.inRange(hsv, lower_damage, upper_damage)
            
            # Calculate damage percentage
            damage_pixels = np.count_nonzero(mask)
            total_pixels = img.shape[0] * img.shape[1]
            damage_ratio = damage_pixels / total_pixels
            
            # Edge detection for structural damage
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.count_nonzero(edges) / total_pixels
            
            # Combine factors for severity score (1-10)
            severity = min(10, int((damage_ratio * 30 + edge_density * 50) * 10) + 1)
            
            return severity
        except Exception as e:
            print(f"Error analyzing damage severity: {e}")
            return 5
    
    def full_analysis(self, image_path: str) -> Dict:
        """Perform full image analysis"""
        is_reused, img_hash = self.check_image_reuse(image_path)
        manipulation_info = self.detect_manipulation(image_path)
        damage_severity = self.analyze_damage_severity(image_path)
        
        return {
            'image_reused': is_reused,
            'image_hash': img_hash,
            'manipulation_detected': manipulation_info['manipulation_detected'],
            'ela_score': manipulation_info['ela_score'],
            'clone_detected': manipulation_info['clone_detected'],
            'metadata_suspicious': manipulation_info['metadata_suspicious'],
            'damage_severity': damage_severity
        }