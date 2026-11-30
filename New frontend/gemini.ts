import { GoogleGenAI, Type } from "@google/genai";

const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY });

export async function analyzeReview(reviewText: string) {
  const response = await ai.models.generateContent({
    model: "gemini-3-flash-preview",
    contents: `Analyze the following e-commerce review for potential indicators of being fake or suspicious. Provide a structured analysis including a suspicion score (0-100), key red flags, and a brief reasoning.

Review: "${reviewText}"`,
    config: {
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          suspicionScore: {
            type: Type.NUMBER,
            description: "Suspicion score from 0 to 100, where 100 is definitely fake.",
          },
          isSuspicious: {
            type: Type.BOOLEAN,
            description: "True if the review is likely fake.",
          },
          redFlags: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
            description: "List of specific linguistic or patterns that suggest it's fake.",
          },
          reasoning: {
            type: Type.STRING,
            description: "Linguistic and contextual reasoning for the score.",
          },
          sentiment: {
            type: Type.STRING,
            enum: ["Positive", "Negative", "Neutral", "Overly Enthusiastic", "Unnaturally Critical", "Mixed"],
            description: "Granular sentiment of the review text. Use 'Overly Enthusiastic' for suspicious praise and 'Unnaturally Critical' for suspicious hate.",
          }
        },
        required: ["suspicionScore", "isSuspicious", "redFlags", "reasoning", "sentiment"],
      },
    },
  });

  return JSON.parse(response.text);
}

export async function searchProductReviews(productName: string) {
  const response = await ai.models.generateContent({
    model: "gemini-3-flash-preview",
    contents: `Find and summarize real user reviews for the product: "${productName}". Look for diverse feedback across different platforms.`,
    config: {
      tools: [{ googleSearch: {} }],
    }
  });

  return response.text;
}
