// testGemini.js

const GEMINI_ENDPOINT =
  'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent';
const GEMINI_API_KEY = 'AIzaSyAfm2fq-ctpqqWWC9R_d81-lwAbRtfizgQ'; // put your key here

async function testGemini() {
  try {
    const response = await fetch(GEMINI_ENDPOINT, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-goog-api-key': GEMINI_API_KEY
      },
      body: JSON.stringify({
        contents: [
          { parts: [{ text: "Hello Gemini, just checking if you work!" }] }
        ]
      })
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log("Gemini API response:", data);
  } catch (error) {
    console.error("Error calling Gemini API:", error);
  }
}

testGemini();
