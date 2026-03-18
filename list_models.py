import google.generativeai as genai

genai.configure(api_key="AIzaSyA7ta12_FapZ9uDDJMhmVdhMOD7tBJ4Oqs")

print("Listing available models:")
for m in genai.list_models():
  if 'generateContent' in m.supported_generation_methods:
    print(m.name)
