
import numpy as np


class NextConceptModel:

    def __init__(self, threshold=0.70, margin_threshold=0.10):

        self.threshold = threshold
        self.margin_threshold = margin_threshold

        self.known_concepts = set()
        self.new_attack_patterns = []

    # Learn predicted concepts
    def learn_concepts(self, model, X):

        predictions = model.predict(X, verbose=0)

        for prediction in predictions:
            concept = int(np.argmax(prediction))
            self.known_concepts.add(concept)

        print("Known Concepts:", sorted(self.known_concepts))

    # Detect unfamiliar patterns
    def detect_new_pattern(self, model, X):

        predictions = model.predict(X, verbose=0)

        results = []

        for i, prediction in enumerate(predictions):

            probabilities = np.asarray(prediction)

            predicted_class = int(np.argmax(probabilities))

            confidence = float(np.max(probabilities))

            sorted_probabilities = np.sort(probabilities)

            if len(sorted_probabilities) > 1:
                second_confidence = float(sorted_probabilities[-2])
            else:
                second_confidence = 0.0

            margin = confidence - second_confidence

            # Update known concepts
            self.known_concepts.add(predicted_class)

            # Check prediction uncertainty
            if (
                confidence < self.threshold
                or margin < self.margin_threshold
            ):

                status = "Unknown Pattern"

                self.new_attack_patterns.append({
                    "sample": i,
                    "predicted_class": predicted_class,
                    "confidence": confidence,
                    "margin": margin
                })

            else:

                status = "Known Pattern"

            results.append({
                "prediction": predicted_class,
                "confidence": confidence,
                "margin": margin,
                "status": status
            })

        return results


if __name__ == "__main__":

    print("Next Concept Model Module Ready!")

