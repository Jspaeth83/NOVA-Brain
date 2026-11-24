from backend.storage.vault.domain_candidate_classifier import (
    DomainCandidateClassifier,
)


def main():

    classifier = (
        DomainCandidateClassifier()
    )

    candidates = [
        "Domaine des Pierres Blanches",
        "Saint-Pourçain Blanc",
        "Saint-Pourçain Rosé",
    ]

    print()
    print(
        "===== DOMAIN CLASSIFIER ====="
    )
    print()

    for candidate in candidates:

        category = (
            classifier.classify(
                candidate
            )
        )

        print(
            f"{candidate} -> "
            f"{category}"
        )

    print()


if __name__ == "__main__":
    main()