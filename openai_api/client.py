
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


def get_car_ai_bio(brand, model_name, model_year):
    prompt_text = (
        f"Crie uma descrição para um carro {brand} {model_name} {model_year} "
        "com apenas 200 caracteres. A descrição deve destacar os pontos fortes "
        "do carro, seu desempenho, conforto e qualquer característica especial "
        "que o torne único. Use um tom persuasivo e amigável para atrair potenciais compradores."
    )

    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "Você é um assistente criativo e persuasivo de marketing automotivo."},
            {"role": "user", "content": prompt_text}
        ],
        max_tokens=150
    )

    # Retorna o texto gerado
    return response.choices[0].message.content


