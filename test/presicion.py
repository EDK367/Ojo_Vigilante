mp_drawing.draw_landmarks(frame, face_landmarks,
                    mp_face_mesh.FACEMESH_IRISES,
                    mp_drawing.DrawingSpec(color = (0, 128, 0), thickness = 1, circle_radius = 1), 
                    mp_drawing.DrawingSpec(color = (255, 255, 255), thickness = 1))