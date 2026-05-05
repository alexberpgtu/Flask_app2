import sys, json                  # sys нужен для передачи argv в QApplication
import serial
import datetime
import configparser
import time
import asyncio

config = configparser.ConfigParser()  # создаём объекта парсера
config.read('c:\\Users\\Myasnikov\\PycharmProjects\\pythonProject_stand_wth_api\\settings.ini')

sport = config.get("Settings", "serial_port")
lim = config.get("Settings", "threshold")
ign_on = config.get("Settings", "ign_on")
ign_off = config.get("Settings", "ign_off")
logpath = config.get("Settings", "logpath")

ser = serial.Serial(port=sport, baudrate=9600, stopbits=serial.STOPBITS_ONE, bytesize=serial.EIGHTBITS)


class release:
    rel = 0

s = release()

class Main:

    dictionary = {"RunTime": "0", "Sleep_count": "0", "Current_State": " "}
    _start_time = time.perf_counter()
    state_trigger = {}

    def flog(self, lines):                            #функция записи в лог-файл
        file = open(logpath, 'a')
        with open(logpath, 'a') as file:
            file.write(lines + '\n')
            file.close

    def upd_json(self):

        with open("data1.json", "w", encoding="utf-8") as file:
            json.dump(Main.dictionary, file)

    def currenttime(self):

        elapsed_time = time.perf_counter() - self._start_time
        tvr = time.strftime("%H:%M:%S", time.gmtime(elapsed_time))
        return tvr

    async def ign(self):

        trig = int(ign_on)
        trig2 = 0
        time.sleep(2)

        while True:

            if trig2 == 0:
                ser.write(bytes('1', encoding='ascii'))
                Main.dictionary["Current_State"] = "On"
                Main.dictionary["RunTime"] = self.currenttime()
                print('ignition_on')
                self.upd_json()
                await asyncio.sleep(trig)
                trig = int(ign_off)
                trig2 = 1

            if trig2 == 1:
                ser.write(bytes('0', encoding='ascii'))
                Main.dictionary["Current_State"] = "Off"
                Main.dictionary["RunTime"] = self.currenttime()
                print('ignition_off')
                self.upd_json()
                await asyncio.sleep(trig)
                trig = int(ign_on)
                trig2 = 0

            if s.rel < 1:
                return

    async def scounter(self):

        limit = 202 * float(lim)    # пересчет в попугаи ардуино
        q = 0                       # триггер записи в лог
        sleep_count = 0             # счетчик спящего режима
        o = 0
        ser.reset_input_buffer()
        #self._start_time = time.perf_counter()

        while True:

            print(self.currenttime())

            i = 0
            str2 = ''
            str3 = ''
            while i < 6:                    # парсим входящие байты в строку
                Data = ser.read()
                str1 = str(Data, 'UTF-8')
                if str1 != '\r' and str1 != '\n':
                    str2 = str1 + str2      # складываем байты в строку
                if str1 == '\r':            # если символ переноса, то прерываем парсинг
                    break
                i += 1

            a = str2[::-1]                  # инвертируем строку

            n = int(a)                      # преобразуем в число
            print(n)
            if n > limit:                   # триггер контроля спящего режима
                o += 1
                print('high', n)
                if 5 > o > 3:
                    print('High State')
                    Main.dictionary["Sleep_count"] = str(sleep_count)
                    Main.dictionary["RunTime"] = str(self.currenttime())
                    q = 0
                    o = 4

            else:
                print('low', n)
                q += 1
                o = 0

            if q == 5:
                from datetime import datetime
                today = datetime.now()
                sleep_count += 1
                print(today, 'sleep_count =', sleep_count)

                now = str(today)
                sc = str(sleep_count)
                sp = [now, 'sleep_count =', sc]  # строка для лога
                lines = str(sp)
                Main.dictionary["Sleep_count"] = str(sleep_count)
                Main.dictionary["RunTime"] = str(self.currenttime())
                self.upd_json()
                self.flog(lines)            # вызов функции записи в лог

            print(Main.dictionary)

            with open("data2.json", "r") as data2:
                Main.state_trigger = json.load(data2)
                print(Main.state_trigger)
                state = Main.state_trigger.get("State", {})
                print(state)
                if state == 'OFF':
                    s.rel = 0

            if s.rel < 1:
                #task1.cancel()
                #task2.cancel()
                return

            await asyncio.sleep(0.1)

    async def jsondump(self):

        while True:
            Main.dictionary["RunTime"] = str(self.currenttime())
            self.upd_json()
            await asyncio.sleep(10)
            if s.rel < 1:
                #task1.cancel()
                #task2.cancel()
                return

    async def _start(self):

        while True:

            with open("data2.json", "r") as data2:
                Main.state_trigger = json.load(data2)
                print(Main.state_trigger)
                state = Main.state_trigger.get("State", {})
                print(s.rel)
                if s.rel < 1:
                    if state == 'ON':
                        s.rel = 1
                        task1 = asyncio.create_task(self.ign())
                        task2 = asyncio.create_task(self.scounter())
                        task3 = asyncio.create_task(self.jsondump())

            await asyncio.sleep(1)

    async def engine(self):

        task1 = asyncio.create_task(self.ign())
        task2 = asyncio.create_task(self.scounter())
        task3 = asyncio.create_task(self.jsondump())
        task4 = asyncio.create_task(self._start())

        await asyncio.wait([task1, task2, task3, task4])

    def _lounch(self):

        asyncio.run(self.engine())
        print('999')


Main()._lounch()
