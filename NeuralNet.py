import random, math

C1 = 0.5

class No():
    def __init__(self, master, numero, layer = 0):

        self.master = master
        self.numero = numero
        self.layer = layer
        self.soma = 0
        self.saida = 0
        self.conexoes = {}

        self.posicao = []
        self.ativo = True
        self.cor = (255, 255, 255)

    def calcula(self):

        if not self.layer == 0:
            self.saida = self.sigmoid(self.soma)
        if self.saida > 1:
            self.saida = 1
        if self.saida < -1:
            self.saida = -1
        if self.saida >= 0:
            self.cor = (self.saida*255*20 if self.saida < 0.05 else 0, self.saida*255*2 if self.saida < 0.5 else 0, self.saida*255 if self.saida >= 0.5 else 0)
        else:
            self.cor = (255, 255, 255)
        for i in self.conexoes:
            if self.conexoes[i].ativo:
                self.master.getNo(self.conexoes[i].para).soma += self.conexoes[i].peso * self.saida


    def sigmoid(self, x):
        x = x*20
        return 1 / (1 + 10 ** (-x))

    def conectadoA(self, no):
        if no.layer == self.layer:
            return False

        if no.layer < self.layer:
            for i in no.conexoes:
                if no.conexoes[i] == self:
                    return True
        else:
            for i in self.conexoes:
                if self.conexoes[i].para == no:
                    return True

        return False

    def clone(self):

        clone = No(self.master, self.numero)
        clone.layer = self.layer
        return clone
    
    def apagaConexoes(self):

        self.conexoes = {}

    def addCon(self, con):

        i = 0
        while True:
            if not i in self.conexoes:
                self.conexoes[i] = con
                break
            i += 1


class Conexao():
    def __init__(self, de, para, peso, nino):
        
        self.de = de
        self.para = para
        self.peso = peso
        self.ativo = True
        self.nino = nino

    def mutaPeso(self, taxa = C1):
        n = random.random()
        if n < taxa:
            self.peso = 2 * random.random() - 1
        else:
            self.peso += random.gauss(0, taxa)
            if self.peso > 1:
                self.peso = 1
            if self.peso < -1:
                self.peso = -1

    def clone(self):

        clone = Conexao(self.de, self.para, self.peso, self.nino)
        clone.ativo = True

        return clone


class Rede():

    #def __init__(self, master, entradas, saidas):
    def __init__(self, master, layers):

        self.llayers = layers
        self.master = master
        self.conexoes = []
        self.nos = {}
        #self.entradas = entradas
        #self.saidas = saidas
        #self.layers = 2
        self.entradas = layers[0]
        self.saidas = layers[-1]
        self.layers = len(layers)
        self.proximoNo = 0
        self.bias = None
        self.proximaConexao = 0
        self.ninos = []

        self.rede = []

        for i in range(self.entradas):
            self.nos[i] = No(self, i)
            self.nos[i].layer = 0
            self.proximoNo += 1

        for i in range(self.saidas):
            n = i + self.entradas
            self.nos[n] = No(self, n)
            self.nos[n].layer = len(layers) - 1
            self.proximoNo += 1
        for i in range(len(layers[1:-1])):
            for j in range(layers[i + 1]):
                n = self.proximoNo
                self.nos[n] = No(self, n)
                self.nos[n].layer = i + 1
                self.proximoNo += 1

        self.nos[self.proximoNo] = No(self, self.proximoNo)
        self.bias = self.proximoNo
        self.proximoNo += 1
        self.nos[self.bias].layer = 0

    def clone(self):

        novo = Rede(self.master, self.llayers)
        novo.layers = self.layers
        novo.proximoNo = self.proximoNo
        novo.bias = self.bias
        novo.proximaConexao = self.proximaConexao
        novo.ninos = self.ninos.copy()

        for i in range(len(self.conexoes)):
            novo.conexoes.append(self.conexoes[i].clone())
        for i in range(len(self.nos)):
            novo.nos[i] = self.nos[i].clone()
            novo.nos[i].master = novo

        return novo

    def getNo(self, numero):
        for i in self.nos:
            if self.nos[i].numero == numero:
                return self.nos[i]

        return None

    def conectaNos(self):

        for i in self.nos:
            self.nos[i].apagaConexoes()
        for i in self.conexoes:

            self.nos[i.de].addCon(i)
            #i.de.addCon(i)

    def feedForward(self, entradas):

        for i in range(len(entradas)):
            self.nos[i].saida = entradas[i]

        self.nos[self.bias].saida = 1

        for i in range(len(self.rede)):

            self.rede[i].calcula()

        lsaidas = []

        for i in range(self.saidas):

            lsaidas.append(self.nos[self.entradas + i].saida)

        for i in range(len(self.nos)):

            self.nos[i].soma = 0

        return lsaidas

    def geraRede(self):

        self.conectaNos()
        self.rede = []
        for i in range(self.layers):
            for j in range(len(self.nos)):
                if self.nos[j].layer == i:
                    self.rede.append(self.nos[j])

    def AddNo(self, ninos):

        if self.conexoes == 0:
            self.addCon(ninos)
            return

        conexaoAleatoria = random.randint(0, len(self.conexoes) - 1)

        while self.conexoes[conexaoAleatoria].para == self.nos[self.bias] and not len(self.conexoes) == 1:

            conexaoAleatoria = random.randint(0, len(self.conexoes) - 1)

        self.conexoes[conexaoAleatoria].ativo = False

        numeroNovoNo = self.proximoNo
        self.nos[numeroNovoNo] = No(self, numeroNovoNo)
        self.proximoNo += 1

        conexaoNIno = self.getNIno(ninos, self.conexoes[conexaoAleatoria].de, numeroNovoNo)
        self.conexoes.append(Conexao(self.conexoes[conexaoAleatoria].de, numeroNovoNo, 1, conexaoNIno))
        
        conexaoNIno = self.getNIno(ninos, self.getNo(numeroNovoNo), self.conexoes[conexaoAleatoria].para)
        self.conexoes.append(Conexao(numeroNovoNo, self.conexoes[conexaoAleatoria].para, self.conexoes[conexaoAleatoria].peso, conexaoNIno))
        self.getNo(numeroNovoNo).layer = self.getNo(self.conexoes[conexaoAleatoria].de).layer + 1
        #self.getNo(numeroNovoNo).layer = self.conexoes[conexaoAleatoria].de.layer + 1

        conexaoNIno = self.getNIno(ninos, self.nos[self.bias], self.getNo(numeroNovoNo))

        self.conexoes.append(Conexao(self.bias, numeroNovoNo, 0, conexaoNIno))

        #if self.getNo(numeroNovoNo).layer == self.conexoes[conexaoAleatoria].para.layer:
        if self.getNo(numeroNovoNo).layer == self.getNo(self.conexoes[conexaoAleatoria].para).layer:
            
            for i in range(len(self.nos)):
                if self.nos[i].layer >= self.getNo(numeroNovoNo).layer:
                    self.nos[i].layer += 1

            self.layers += 1

        self.conectaNos()

    def conectaTudo(self, ninos):

        for i in range(len(self.nos)):
            for j in range(len(self.nos)):
                if (self.nos[i].layer + 1 == self.nos[j].layer) and not self.nos[i] == self.bias:
                    conexaoNIno = self.getNIno(ninos, self.nos[i], self.nos[j])
                    self.conexoes.append(
                        Conexao(i, j, random.random() * 2 - 1, conexaoNIno))
                    self.conectaNos()
    def conectaBias(self, ninos):

        for j in range(len(self.nos)):
            if self.nos[self.bias].layer < self.nos[j].layer:
                conexaoNIno = self.getNIno(ninos, self.nos[self.bias], self.nos[j])
                self.conexoes.append(
                    Conexao(self.bias, j, random.random() * 2 - 1, conexaoNIno))
                self.conectaNos()


    def addCon(self, ninos):

        if self.totalConectado():

            print(".",  end = '')
            return

        noAleatorio1 = random.randint(0, len(self.nos) - 1)
        noAleatorio2 = random.randint(0, len(self.nos) - 1)

        while self.conexaoAleatoriaErrada(noAleatorio1, noAleatorio2):

            noAleatorio1 = random.randint(0, len(self.nos) - 1)
            noAleatorio2 = random.randint(0, len(self.nos) - 1)

        temp = 0
        if self.nos[noAleatorio1].layer > self.nos[noAleatorio2].layer:

            temp = noAleatorio2
            noAleatorio2 = noAleatorio1
            noAleatorio1 = temp

        conexaoNIno = self.getNIno(ninos, self.nos[noAleatorio1], self.nos[noAleatorio2])


        #self.conexoes.append(Conexao(self.nos[noAleatorio1], self.nos[noAleatorio2], random.random()*2-1, conexaoNIno))
        self.conexoes.append(
            Conexao(noAleatorio1, noAleatorio2, random.random() * 2 - 1, conexaoNIno))
        self.conectaNos()

    def conexaoAleatoriaErrada(self, a1, a2):

        if self.nos[a1].layer == self.nos[a2].layer:
            return True
        if self.nos[a1].conectadoA(self.nos[a2]):
            return True

        return False

    def getNIno(self, ninos, de, para):

        eNovo = True

        conexaoNIno = self.proximaConexao

        for i in range(len(ninos)):

            if ninos[i].matches(self, de, para):
                
                eNovo = False
                conexaoNIno = ninos[i].nino
                break

        if eNovo:

            innoNumbers = []
            
            for i in range(len(self.conexoes)):

                innoNumbers.append(self.conexoes[i].nino)

            self.ninos.append(Historico(de, para, conexaoNIno, innoNumbers))
            #self.ninos.append(Historico(de.numero, para.numero, conexaoNIno, innoNumbers))
            self.proximaConexao += 1

        return conexaoNIno

    def totalConectado(self):

        maxConec = 0
        nosNosLayers = []
        for i in range(self.layers):
            nosNosLayers.append(0)

        for i in range(len(self.nos)):

            nosNosLayers[self.nos[i].layer] += 1

        for i in range(self.layers - 1):

            nosNaFrente = 0

            for j in range(i + 1, self.layers):

                nosNaFrente += nosNosLayers[j]

            maxConec += nosNosLayers[i] * nosNaFrente

        if maxConec == len(self.conexoes):

            return True

        return False

    def muta(self, ninos, taxa = C1):

        if len(self.conexoes) == 0:

            self.addCon(ninos)

        rand = random.random()

        #if rand < 0.8:
        if True:

            for i in self.conexoes:
                i.mutaPeso(taxa)

        if rand < 0.08:
        #if False:

            self.addCon(ninos)
        if rand < 0.04:
        #if False:

            self.addCon(ninos)
        """

        if rand < 0.02:

            self.AddNo(ninos)
        """

class Historico():

    def __init__(self, de, para, nino, ninos):
        
        self.de = de
        self.para = para
        self.nino = nino
        self.ninos = ninos.copy()

    def matches(self, rede, de, para):

        if len(rede.conexoes) == len(self.ninos):
            if de.numero == self.de and para.numero == self.para:
                for i in range(len(rede.conexoes)):
                    if not rede.conexoes[i].nino in self.ninos:
                        return False

                return True

        return False

def main():

    rede = Rede(7, 3)
    for i in range(50):
        rede.addCon(rede.ninos)
    rede.geraRede()
    rede.conectaNos()

    
    print(rede.feedForward([1, 1, 1, 1, 1, 1, 1]))


if __name__ == '__main__':
    main()