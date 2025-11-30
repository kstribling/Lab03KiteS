import google.generativeai as genai

genai.configure(api_key="AIzaSyAC_iondGZke92Bn_HxWgGte4EqhJ37rHA")

models = genai.list_models()

for m in models:
    print(m.name)
