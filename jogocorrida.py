import math, cv2, numpy, NeuralNet, pygame, random
from PIL import Image

LARGURA = 600
ALTURA = 400
DIAGONAL = (400**2 + 600**2)**(1/2)
LARGURA_CARRINHO = 21
ALTURA_CARRINHO = 21
FPS = 10
SAIDAS = 2
MEIO = 8
ANGULOS = [-90, -75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75, 90]
#ANGULOS = [0, 45, -45, 60, -60]
#ANGULOS = [0, 45, -45, 60, -60, 90, -90]
#ANGULOS = [-90, -60, -45, 0, 45, 60, 90]
#ANGULOS = [0, 45, -45]
#ANGULOS = [-90, -45, 0, 45, 90]
SENSORES = len(ANGULOS)
ENTRADAS = SENSORES + 1
PASSO = 5
LIMITE = 50
TAXAM = 0.9
SHOWD = False
DMAX = 300
VELMAX = 5
CURMAX = 10

class Carro():
    def __init__(self, ID, master, saidax, saiday, anguloSaida, imagem = 'carrinholow.png', cerebro = None):

        self.master = master
        self.id = ID
        self.angulo = anguloSaida
        self.aceleracao = 0
        self.velocidade = 0
        self.posx = saidax
        self.posy = saiday
        self.curva = 0
        self.vivo = True
        self.imagem = cv2.imread(imagem, cv2.IMREAD_COLOR)
        self.imagemPy = pygame.image.load(imagem)
        self.fixacao = (10, 10)
        self.cont = 0
        self.velmax = 0
        self.distancia = 0
        self.desenha = False
        self.tempo = None
        self.terminou = False

        self.pontuacao = self.master.distanciaParaChegada[self.posy][self.posx]
        self.pontuacaoAnterior = self.master.distanciaParaChegada[self.posy][self.posx]
        self.pontuacaoMin = None

        if cerebro == None:
            self.cerebro = NeuralNet.Rede(self, [ENTRADAS, MEIO, SAIDAS])
            #self.cerebro.muta()
        else:
            self.cerebro = cerebro
            cerebro.master = self
        self.sensores = []
        for angulo in ANGULOS:
            self.sensores.append(Sensor(self, angulo, angulo))
            #print(self.sensores[-1].anguloReal)

        self.setaPosicaoDosNeoronios()

    def setaPosicaoDosNeoronios(self):

        for i in range(self.cerebro.layers):
            posicao = 0
            for j in self.cerebro.nos:
                if self.cerebro.nos[j].layer == i:
                    self.cerebro.nos[j].posicao = posicao
                    posicao += 1

    def feedForward(self):

        if self.vivo:
            bateu = False
            entradas = []
            for sensor in self.sensores:
                entradas.append(sensor.retornaDistancia() / DMAX)
                #print(entradas[-1])
                if entradas[-1] * DMAX < 5:
                    bateu = True
            entradas.append(self.velocidade/5)
            #print(entradas[0], end = ' ')

            saidas = self.cerebro.feedForward(entradas)
            curh = 0
            cura = 0

            self.aceleracao = 0.1 * (saidas[0] - 0.5)
            self.curva = 2 * CURMAX * (saidas[1] - 0.5)

            if bateu:
                self.vivo = False
                self.tempo = self.master.tempo
                self.velocidade = 0
                #print(entradas)
        else:
            self.velocidade = 0
            self.curva = 0
            self.aceleracao = 0

    def atualizaPos(self):


        self.velocidade += self.aceleracao
        if not self.velocidade == 0:

            self.angulo += self.curva

        if self.velocidade > VELMAX:
            self.velocidade = VELMAX

        self.distancia += self.velocidade

        if self.velocidade > self.velmax:
            self.velmax = self.velocidade


        self.posx -= self.velocidade * math.sin(-self.angulo*math.pi/180)
        self.posy -= self.velocidade * math.cos(-self.angulo*math.pi/180)

        if self.posx > LARGURA - 1:
            self.posx = LARGURA - 1
        if self.posx < 0:
            self.posx = 0
        if self.posy > ALTURA - 1:
            self.posy = ALTURA - 1
        if self.posy < 0:
            self.posy = 0

        self.pontuacao = self.master.distanciaParaChegada[int(self.posy)][int(self.posx)]

        if not self.pontuacao == -1:
            if self.pontuacaoMin == None:
                self.pontuacaoMin = self.pontuacao
            self.pontuacaoAnterior = self.pontuacao
            if self.pontuacao < self.pontuacaoMin:
                self.pontuacaoMin = self.pontuacao
                self.cont = 0
            else:
                self.cont += 1

        #if self.pontuacao > self.pontuacaoMin + 30:
        if False:
            self.vivo = False
            self.tempo = self.master.tempo

        if self.cont > LIMITE or self.velocidade < 0:

            self.vivo = False
            self.tempo = self.master.tempo


        """
        if self.posx > 585:
            self.posx = 15
        if self.posx < 15:
            self.posx = 585
        if self.posy > 385:
            self.posy = 15
        if self.posy < 15:
            self.posy = 385
        """
    def desenhaCarrinho(self):
        
        carro = pygame.transform.rotate(self.imagemPy, -self.angulo)
        width = int(carro.get_width())
        height = int(carro.get_height())
        self.master.tela.blit(carro, [self.posx - width / 2, self.posy - height / 2, LARGURA_CARRINHO, ALTURA_CARRINHO])

    def desenhaRede(self, x, y, w, h):

        espacox = int(w / self.cerebro.layers)
        espacoy = int(h / self.cerebro.entradas)
        layeranterior = 0

        for i in range(len(self.cerebro.nos)):

            pygame.draw.circle(self.master.tela, self.cerebro.nos[i].cor, (x + espacox * self.cerebro.nos[i].layer, y + espacoy * self.cerebro.nos[i].posicao), 5)
            for j in self.cerebro.nos[i].conexoes:
                if self.cerebro.nos[i].conexoes[j].peso > 0:
                    cor = (0, 0, int(self.cerebro.nos[i].conexoes[j].peso*255))
                else:
                    cor = (-int(self.cerebro.nos[i].conexoes[j].peso * 255), 0, 0)
                #line(surface, color, start_pos, end_pos, width)
                pygame.draw.line(self.master.tela, cor, (x + espacox * self.cerebro.nos[i].layer, y + espacoy * self.cerebro.nos[i].posicao),
                                 (x + espacox * self.cerebro.nos[self.cerebro.nos[i].conexoes[j].para].layer, y +
                                  espacoy * self.cerebro.nos[self.cerebro.nos[i].conexoes[j].para].posicao), 1)
    def desenhaCoroa(self):

        pygame.draw.circle(self.master.tela, (255, 255, 0),
                           (int(self.posx), int(self.posy)), 3)

class Pista():
    def __init__(self, pista, angulo):

        self.tempo = 0

        self.carrinhoLaranja = pygame.image.load('carrinholaranja.png')
        self.carrinhoLilas = pygame.image.load('carrinholilas.png')
        
        self.pista = cv2.imread(pista, cv2.IMREAD_COLOR)
        self.pistaPy = pygame.image.load(pista)
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption('Corrida')
        #self.tela = self.pista.copy()
        self.largura = self.pista.shape[1]
        self.altura = self.pista.shape[0]
        self.pistaCorreta = numpy.zeros((self.altura, self.largura))
        self.imgPistaCorreta = numpy.zeros((self.altura, self.largura))
        self.distanciaParaChegada = numpy.zeros((self.altura, self.largura))
        self.saida = None
        self.angulo = angulo

        for i in range(self.altura):
            for j in range(self.largura):
                if numpy.all(self.pista[i][j] == [127, 127, 127]) or numpy.all(self.pista[i][j] == [0, 0, 0]) or numpy.all(self.pista[i][j] == [255, 255, 255]):
                    self.pistaCorreta[i][j] = 1
                    self.imgPistaCorreta[i][j] = 255
                else:
                    self.pistaCorreta[i][j] = 0
                    self.imgPistaCorreta[i][j] = 0

        cv2.imwrite('pistacerta.png', self.imgPistaCorreta)
        self.imgPistaCorreta = numpy.zeros((self.altura, self.largura, 3), numpy.uint8)
        
        pixelsDistancia = []
        for i in range(self.altura):
            for j in range(self.largura):
                if numpy.all(self.pista[i][j] == [0, 0, 0]):
                    self.distanciaParaChegada[i][j] = 0
                    pixelsDistancia.append([i, j])
                else:
                    self.distanciaParaChegada[i][j] = -1

        self.saida = self.media(pixelsDistancia)

        contagem = 0
        d = 1
        while True:
            novosPixels = []
            #print(pixelsDistancia)
            continua = False
            for i in pixelsDistancia:
                for j in range(-1,2):
                    for k in range(-1,2):
                
                        #if not (j == k or (j == -1 and k == 1) or (j == 1 and k == -1)):
                        if True:

                            if numpy.all(self.pista[i[0] + j][i[1] + k] == [127, 127, 127]):
                                #print('8', end='')
                                if not self.distanciaParaChegada[i[0]+j][i[1]+k] <= d or self.distanciaParaChegada[i[0]+j][i[1]+k] == -1:
                                    #print('h', end = '')
                                    self.distanciaParaChegada[i[0] + j][i[1] + k] = d
                                    novosPixels.append([i[0] + j, i[1] + k])
                                    continua = True
                                    contagem += 1
                                    if SHOWD == True:
                                        if contagem % 200 == 0:
                                        #if False:

                                            for l in range(self.altura):
                                                for m in range(self.largura):
                                                    if not int(self.distanciaParaChegada[l][m]) == -1:
                                                        self.imgPistaCorreta[l][m] = [int(self.distanciaParaChegada[l][m] * 255 / d), 0, 255 - int(self.distanciaParaChegada[l][m] * 255 / d)]
                                    
            if not continua:
                for l in range(self.altura):
                    for m in range(self.largura):
                        if not int(self.distanciaParaChegada[l][m]) == -1:
                                                    
                            self.imgPistaCorreta[l][m] = [int(self.distanciaParaChegada[l][m] * 255 / d), 0, 255 - int(self.distanciaParaChegada[l][m] * 255 / d)]
            
                cv2.imwrite('Distancia.png', self.imgPistaCorreta)
            if SHOWD == True:
                cv2.imshow('distancia', self.imgPistaCorreta)
                cv2.waitKey(1) & 0xff
                                    

            if not continua:
                imgDistancia = numpy.zeros((self.altura, self.largura, 3), numpy.uint8)
                for i in range(self.altura):
                    for j in range(self.largura):
                        if int(self.distanciaParaChegada[i][j]) == -1:
                            imgDistancia[i][j] = [0,0,0]
                        else:
                            imgDistancia[i][j] = [int(self.distanciaParaChegada[i][j] * 255 / d), 0, 255 - int(self.distanciaParaChegada[i][j] * 255 / d)]
                            #print(self.distanciaParaChegada[i][j])
                        
                cv2.imwrite('matrizDistancia.png', imgDistancia)
                #cv2.imshow('Matriz Distancia', imgDistancia)
                #cv2.waitKey(30) & 0xff
                #cv2.imshow('Pista', self.pista)
                #print(self.distanciaParaChegada)
                #print(contagem)
                print('Pista carregada')
                break
            pixelsDistancia = novosPixels
            d += 1

    def media(self, lista):

        s1 = 0
        s2 = 0

        for i in lista:
            s1 += i[0]
            s2 += i[1]

        return[s1/len(lista), s2/len(lista)]
    def desenha(self):

        self.tela.blit(self.pistaPy, [0, 0, LARGURA, ALTURA])


class Populacao():
    """
    def __init__(self, tamanho, pista):
        self.carros = {}
        for i in range(tamanho):
            self.carros[i] = Carro(i, self, pista.saida[1], pista.saida[0], 270)
    """

    def __init__(self, master, saidax, saiday, tamanho, anguloSaida, modelo = None, taxa = None):

        self.master = master
        self.pop = []
        self.tamanho = tamanho
        self.melhor = None
        self.maiorDistancia = 0
        self.gen = 0
        self.ninos = []
        self.genCarros = []
        self.tipos = []
        self.taxa = taxa

        if modelo == None:

            for i in range(tamanho):
                self.pop.append(Carro(i, self.master, saidax, saiday, anguloSaida))
                self.pop[-1].cerebro.geraRede()
                self.pop[-1].cerebro.conectaTudo(self.ninos)
                self.pop[-1].cerebro.conectaBias(self.ninos)
                self.pop[-1].cerebro.muta(self.ninos)

        else:
            """
            for i in range(tamanho):

                #if i < tamanho * TAXAM:

                self.pop.append(Carro(i, self.master, saidax, saiday, anguloSaida, cerebro = modelo.cerebro.clone()))
                if i == 0:

                    self.pop[-1].cerebro.geraRede()
                    self.pop[-1].imagemPy = self.master.carrinhoLilas

                elif i / tamanho < 0.1:

                    self.pop[-1].cerebro.geraRede()
                    self.pop[-1].cerebro.muta(self.ninos, taxa = i / tamanho)

                elif i / tamanho < 0.3:
                    self.pop[-1].cerebro.geraRede()
                    self.pop[-1].cerebro.muta(self.ninos, taxa = i / tamanho)
                    self.pop[-1].imagemPy = pygame.image.load('carrinhoverde.png')
                else:
                    self.pop[-1].cerebro.geraRede()
                    self.pop[-1].cerebro.muta(self.ninos, taxa= self.taxa)
                    self.pop[-1].imagemPy = pygame.image.load('carrinhovermelho.png')
              
                self.pop.append(Carro(i, self.master, saidax, saiday, anguloSaida))
                self.pop[-1].cerebro.geraRede()
                self.pop[-1].cerebro.conectaTudo(self.ninos)
                self.pop[-1].cerebro.muta(self.ninos)
                self.pop[-1].imagemPy = pygame.image.load('carrinhoverde.png')
            """
            n = 0
            for i in modelo:

                for j in range(int(1 / taxa)):
                    if n <= self.tamanho:
                        if not j == 0:
                            self.pop.append(Carro(n, self.master, saidax, saiday, anguloSaida, cerebro = i.cerebro.clone()))
                            self.pop[-1].cerebro.geraRede()
                            self.pop[-1].cerebro.muta(self.ninos, taxa = j / (tamanho * 3))
                            self.pop[-1].terminou = False
                        else:
                            self.pop.append(Carro(n, self.master, saidax, saiday, anguloSaida, cerebro=i.cerebro.clone()))
                            self.pop[-1].cerebro.geraRede()
                            self.pop[-1].imagemPy = pygame.image.load('carrinhoverde.png')
                            self.pop[-1].terminou = False
                    else:
                        break

                    n += 1


    def verificaVivos(self):

        for i in self.pop:
            if i.vivo:
                return True
        return False

    def verificaMelhor(self):

        for i in self.pop:
            if self.melhor == None:
                self.melhor = i

            if i.pontuacaoAnterior < self.melhor.pontuacaoAnterior:

                self.melhor = i

            elif i.pontuacaoAnterior == self.melhor.pontuacaoAnterior:

                if i.velmax > self.melhor.velmax or i.distancia > self.melhor.distancia:

                    self.melhor = i


        return i

    def verificaMelhores(self, taxa):

        melhores = []

        while len(melhores) / self.tamanho < taxa:

            melhor = None

            for i in self.pop:

                if i in melhores:
                    continue
                if melhor == None:
                    melhor = i
                if i.terminou:
                    if not melhor.terminou:
                        melhor = i
                    else:
                        if i.tempo < melhor.tempo:
                            melhor = i
                elif not melhor.terminou:
                    if i.pontuacaoAnterior < melhor.pontuacaoAnterior:
                        melhor = i
                    elif i.pontuacaoAnterior == melhor.pontuacaoAnterior:
                        if i.tempo < melhor.tempo:
                            melhor = i


            melhores.append(melhor)
        if True:
            print()
            for i in melhores:

                print("Id:", end = " ")
                print(i.id, end = ' ')
                print("Distancia:", end=" ")
                print(i.distancia, end=' ')
                print("Falta:", end=" ")
                print(i.pontuacaoAnterior, end=' ')
                print("Tempo:", end=" ")
                print(i.tempo, end=' ')
                if i.terminou:
                    print("Terminou")
                else:
                    print()

        return melhores




class Sensor():

    def __init__(self,master, ID, angulo, passo = PASSO, desenha = False):
        
        self.id = ID
        self.master = master
        self.angulo = angulo
        self.posx = self.master.posx
        self.posy = self.master.posy
        self.passo = passo
        self.anguloReal = self.angulo + self.master.angulo
        self.desenha = self.master.desenha

    def retornaDistancia(self):

        self.posx = self.master.posx
        self.posy = self.master.posy
        self.posxini = self.master.posx
        self.posyini = self.master.posy
        self.teste = False
        self.anguloReal = -(self.angulo + self.master.angulo)
        p = self.passo
        d = 0
        while True:
            
            self.posx -= p * math.sin(self.anguloReal*math.pi/180)
            self.posy -= p * math.cos(self.anguloReal*math.pi/180)
            if self.posx > LARGURA - 1:
                self.posx = LARGURA - 1
                print('*', end = '')
                break
            if self.posx < 1:
                self.posx = 1
                print('*', end='')
                break
            if self.posy > ALTURA - 1:
                self.posy = ALTURA - 1
                print('*', end='')
                break
            if self.posy < 1:
                self.posy = 1
                print('*', end='')
                break
            
            d+= p

            if self.master.master.pistaCorreta[int(self.posy)][int(self.posx)] == self.teste:
                if not (p < 1 and p > -1):
                    self.teste = not self.teste
                    p = -p/2
                else:
                    if self.master.desenha:
                        pygame.draw.line(self.master.master.tela, (255, 0, 0), (int(self.posxini), int(self.posyini)), (int(self.posx), int(self.posy)), 1)
                        #cv2.imshow('Pista', self.master.master.pista)
                        #cv2.waitKey(1) & 0xff
                    break
            else:
                if d > DMAX:
                    if self.master.desenha:
                        pygame.draw.line(self.master.master.tela, (255, 0, 0), (int(self.posxini), int(self.posyini)), (int(self.posx), int(self.posy)), 1)
                        #cv2.imshow('Pista', self.master.master.pista)
                        #cv2.waitKey(1) & 0xff
                    d = DMAX
                    break
        return d

def convertCv2ToPil(img):
    
    img2 = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return Image.fromarray(img2)

def main():

    pygame.init()
    clock = pygame.time.Clock()
    nomePista = 'pista2.png'
    angulo = 270


    pista = Pista(nomePista, 270)
    carro1 = Carro(0, pista, 400, 50, 270)
    carro2 = Carro(1, pista, 400, 40, 270)
    carro3 = Carro(2, pista, 400, 30, 270)
    carro1.aceleracao = 1 / 50
    carro2.aceleracao = 1 / 60
    carro3.aceleracao = 1 / 70
    carro1.curva = 1
    carro2.curva = -1
    #input('Começar?')
    
    sair = False
    
    #while not sair:
    while not sair:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sair = True
        pista.desenha()
        carro1.desenhaCarrinho()
        carro1.atualizaPos()
        carro2.desenhaCarrinho()
        carro2.atualizaPos()
        carro3.desenhaCarrinho()
        carro3.atualizaPos()
        
        pygame.display.update()

        clock.tick(FPS)
    pygame.quit()
    quit()


if __name__ == '__main__':
    main()





        



