import json
from Projeto05 import calculaScore


CAMINHO_CATALOGO = "dados/catalogo.json"
CAMINHO_CASOS ="golden_score.json"


def carregaCatalogo():
    with open(CAMINHO_CATALOGO, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    return dados["cursos"]


def carregaCasos():
    with open(CAMINHO_CASOS, "r", encoding="utf-8") as arquivo:
        golden_set = json.load(arquivo)
        casos = golden_set["casos"]
    return casos


def carregaFila():
    with open(CAMINHO_CASOS, "r", encoding="utf-8") as arquivo:
        golden_set = json.load(arquivo)
        casos = golden_set["casos_fila"]
    return casos


def rodarFila(caso_fila, catalogo):
    casoCorreto = True
    motivo = ""
    entrada = caso_fila["entrada"]
    lista_obtida = []
    fora_lista_obtido = []

    catalogo = catalogo + caso_fila.get("catalogo_extra", [])

    notas, naoConsentido = calculaScore(entrada, catalogo)

    for nota in notas :
        lista_obtida.append(nota["lead_id"])

    for item in naoConsentido :
        fora_lista_obtido.append(item["lead_id"])


    if lista_obtida != caso_fila["esperado"]["ordem"]:
        casoCorreto = False
        motivo += f"\nCampo ordem incorreto, esperado: {caso_fila["esperado"]["ordem"]} | recebido: {lista_obtida}"

    if sorted(fora_lista_obtido) != sorted(caso_fila["esperado"]["fora_da_fila"]):
        casoCorreto = False
        motivo += f"\nCampo fora_fila, esperado: {caso_fila["esperado"]["fora_da_fila"]} | recebido: {fora_lista_obtido}"


    return casoCorreto, motivo


def rodarCaso(case, catalogo):
    casoCorreto = True
    motivo = ""
    entrada = [case["entrada"]]
    lead_id = case["entrada"]["lead_id"]

    catalogo = catalogo + case.get("catalogo_extra", [])

    notas, naoConsentido = calculaScore(entrada, catalogo)

    if "na_fila" in case["esperado"]:
        presenteEmNaoConsentido = False
        for item in naoConsentido:
            if item["lead_id"] == lead_id:
                presenteEmNaoConsentido = True
        na_fila_obtido = not presenteEmNaoConsentido
        na_fila_esperado = case["esperado"]["na_fila"]
        if na_fila_esperado != na_fila_obtido:
            casoCorreto = False
            motivo += f"\n Campo: na_fila incorreto, esperado: {na_fila_esperado} | recebido: {na_fila_obtido}"
    elif len(notas) == 0:
        casoCorreto = False
        motivo += "\n O lead não apareceu na fila"
    else:
        for campo, valor in case["esperado"].items():
            if valor != notas[0][campo]:
                casoCorreto = False
                motivo += f"\n Campo: {campo} incorreto, esperado: {valor} | recebido: {notas[0][campo]}"

    return casoCorreto, motivo





def main():
    catalogo = carregaCatalogo()
    casos = carregaCasos()
    filas = carregaFila()

    for case in casos:
            casoCorreto, motivo=rodarCaso(case, catalogo)
            if casoCorreto is True :
                print("CASO" , case["id"] , "APROVADO")
            else:
                print("CASO", case["id"], "REPROVADO", "\n MOTIVO:" + motivo)

    for fila in filas:
        casoCorreto, motivo = rodarFila(fila, catalogo)
        if casoCorreto is True:
            print("CASO", fila["id"], "APROVADO")
        else:
            print("CASO", fila["id"], "REPROVADO", "\n MOTIVO:" + motivo)

if __name__ == "__main__": main()