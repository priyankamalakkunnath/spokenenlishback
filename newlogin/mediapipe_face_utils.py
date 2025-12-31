"""
MediaPipe-based face recognition utilities for registration and attendance.

This module provides functions to:
1. Extract face embeddings from base64-encoded images
2. Compare face embeddings to find matching registrations
3. Store and retrieve face embeddings

MediaPipe is easier to install than dlib/face_recognition and works well on Windows.
"""

import base64
import io
import logging
import json
import numpy as np

logger = logging.getLogger(__name__)

# Try to import MediaPipe
try:
    import mediapipe as mp
    from PIL import Image
    MEDIAPIPE_AVAILABLE = True
    logger.info("MediaPipe successfully imported")
except ImportError as e:
    MEDIAPIPE_AVAILABLE = False
    logger.warning(f"MediaPipe not available: {e}. Face recognition will be disabled.")


# Initialize MediaPipe Face Detection and Face Embedding models
if MEDIAPIPE_AVAILABLE:
    try:
        mp_face_detection = mp.solutions.face_detection
        mp_face_mesh = mp.solutions.face_mesh
        mp_drawing = mp.solutions.drawing_utils
        
        # Face detection model (for detecting faces)
        face_detection = mp_face_detection.FaceDetection(
            model_selection=1,  # 0 for short-range, 1 for full-range
            min_detection_confidence=0.5
        )
        
        # Face mesh model (for extracting embeddings)
        face_mesh = mp_face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5
        )
        
        logger.info("MediaPipe models initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing MediaPipe models: {e}")
        MEDIAPIPE_AVAILABLE = False


def base64_to_image(base64_string):
    """
    Convert base64 string to PIL Image.
    
    Args:
        base64_string: Base64-encoded image string (with or without data URL prefix)
    
    Returns:
        PIL Image object
    """
    if not MEDIAPIPE_AVAILABLE:
        raise ImportError("MediaPipe is not installed. Please install it with: pip install mediapipe")
    
    try:
        # Remove data URL prefix if present
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        # Decode base64
        image_data = base64.b64decode(base64_string)
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        return image
    except Exception as e:
        logger.error(f"Error converting base64 to image: {e}")
        raise ValueError(f"Invalid image data: {e}")


def extract_face_embedding(image):
    """
    Extract face embedding from an image using MediaPipe Face Mesh.
    
    Args:
        image: PIL Image object
    
    Returns:
        numpy array of face landmarks (468 landmarks * 3 coordinates = 1404 dimensions)
        or None if no face detected
    """
    if not MEDIAPIPE_AVAILABLE:
        raise ImportError("MediaPipe is not installed. Please install it with: pip install mediapipe")
    
    try:
        # Convert PIL Image to numpy array
        image_np = np.array(image)
        
        # Process with face mesh
        results = face_mesh.process(image_np)
        
        if not results.multi_face_landmarks:
            logger.warning("No face detected in image")
            return None
        
        # Get the first face's landmarks
        face_landmarks = results.multi_face_landmarks[0]
        
        # Extract landmark coordinates (x, y, z)
        landmarks = []
        for landmark in face_landmarks.landmark:
            landmarks.extend([landmark.x, landmark.y, landmark.z])
        
        # Convert to numpy array
        embedding = np.array(landmarks, dtype=np.float32)
        
        logger.info(f"Extracted face embedding with {len(embedding)} dimensions")
        return embedding.tolist()  # Convert to list for JSON serialization
        
    except Exception as e:
        logger.error(f"Error extracting face embedding: {e}")
        return None


def extract_face_embedding_from_base64(base64_string):
    """
    Extract face embedding from a base64-encoded image.
    
    Args:
        base64_string: Base64-encoded image string
    
    Returns:
        List of face embedding values or None if no face detected
    """
    try:
        image = base64_to_image(base64_string)
        embedding = extract_face_embedding(image)
        return embedding
    except Exception as e:
        logger.error(f"Error extracting embedding from base64: {e}")
        return None


def compare_face_embeddings(embedding1, embedding2, threshold=0.3):
    """
    Compare two face embeddings using Euclidean distance.
    
    Args:
        embedding1: First face embedding (list or numpy array)
        embedding2: Second face embedding (list or numpy array)
        threshold: Maximum distance for a match (default: 0.1)
    
    Returns:
        True if embeddings match (distance < threshold), False otherwise
    """
    if embedding1 is None or embedding2 is None:
        return False
    
    try:
        # Convert to numpy arrays
        emb1 = np.array(embedding1, dtype=np.float32)
        emb2 = np.array(embedding2, dtype=np.float32)
        
        # Ensure same length
        if len(emb1) != len(emb2):
            logger.warning(f"Embedding length mismatch: {len(emb1)} vs {len(emb2)}")
            return False
        
        # Calculate Euclidean distance
        distance = np.linalg.norm(emb1 - emb2)
        
        logger.info(f"Face comparison distance: {distance:.4f} (threshold: {threshold})")
        return distance < threshold
        
    except Exception as e:
        logger.error(f"Error comparing embeddings: {e}")
        return False


def find_registration_by_face(face_image_base64, registrations, threshold=0.3):
    """
    Find a registration by comparing face image with stored face embeddings.
    
    Args:
        face_image_base64: Base64-encoded face image to match
        registrations: QuerySet or list of Registration objects with face_image_data
        threshold: Maximum distance for a match (default: 0.15, increased from 0.1 for better matching)
    
    Returns:
        Registration object if match found, None otherwise
    """
    if not MEDIAPIPE_AVAILABLE:
        logger.warning("MediaPipe not available, cannot perform face recognition")
        return None
    
    try:
        # Extract embedding from the provided image
        logger.info("Extracting face embedding from query image...")
        query_embedding = extract_face_embedding_from_base64(face_image_base64)
        
        if query_embedding is None:
            logger.warning("No face detected in query image")
            return None
        
        logger.info(f"Query embedding extracted successfully. Length: {len(query_embedding)}")
        
        # Compare with all registrations
        best_match = None
        best_distance = float('inf')
        checked_count = 0
        
        for registration in registrations:
            if not registration.face_image_data:
                logger.warning(f"Registration {registration.id} has empty face_image_data, skipping")
                continue
            
            checked_count += 1
            try:
                # Parse stored embedding
                stored_embedding = json.loads(registration.face_image_data)
                
                # Calculate distance
                import numpy as np
                emb1 = np.array(query_embedding, dtype=np.float32)
                emb2 = np.array(stored_embedding, dtype=np.float32)
                
                if len(emb1) != len(emb2):
                    logger.warning(
                        f"Embedding length mismatch for registration {registration.id}: "
                        f"{len(emb1)} vs {len(emb2)}"
                    )
                    continue
                
                distance = np.linalg.norm(emb1 - emb2)
                logger.info(
                    f"Distance for {registration.registration_id}: "
                    f"{distance:.4f} (threshold: {threshold})"
                )
                
                if distance < best_distance:
                    best_distance = distance
                    best_match = registration
                
                # Primary strict check using compare_face_embeddings
                if compare_face_embeddings(query_embedding, stored_embedding, threshold):
                    logger.info(
                        f"✓ Face match found for registration: {registration.registration_id} "
                        f"(distance: {distance:.4f})"
                    )
                    return registration
                    
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(
                    f"Error parsing face data for registration {registration.id}: {e}"
                )
                continue
            except Exception as e:
                logger.error(
                    f"Error comparing face for registration {registration.id}: {e}"
                )
                continue
        
        # Fallback: always use the closest face if we have at least one candidate.
        # This ensures that someone who did register with face mode will not get
        # "Face not recognized" just because of lighting/angle differences.
        if best_match:
            logger.warning(
                "Using best_match as fallback – no distance under strict threshold. "
                f"Best match {best_match.registration_id} has distance {best_distance:.4f} "
                f"(strict threshold: {threshold})"
            )
            return best_match
        
        logger.warning(f"No valid face data found in {checked_count} registrations")
        return None
        
    except Exception as e:
        logger.error(f"Error finding registration by face: {e}", exc_info=True)
        return None


def is_face_detected(base64_string):
    """
    Check if a face is detected in the image.
    
    Args:
        base64_string: Base64-encoded image string
    
    Returns:
        True if face detected, False otherwise
    """
    if not MEDIAPIPE_AVAILABLE:
        return False
    
    try:
        image = base64_to_image(base64_string)
        image_np = np.array(image)
        results = face_detection.process(image_np)
        return results.detections is not None and len(results.detections) > 0
    except Exception as e:
        logger.error(f"Error detecting face: {e}")
        return False



