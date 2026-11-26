const API_URL =
    "http://127.0.0.1:8000";

export async function getBrainAnalysis() {

    const response = await fetch(
        `${API_URL}/brain/analyze`
    );

    if (!response.ok) {

        throw new Error(
            "Erreur API NOVA Brain"
        );
    }

    return response.json();
}