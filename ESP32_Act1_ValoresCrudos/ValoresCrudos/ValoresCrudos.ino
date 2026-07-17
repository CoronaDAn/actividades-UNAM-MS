// ==========================================
// PROGRAMA DE EXTRACCIÓN DE VALORES CRUDOS (ADC)
// ==========================================

const int pinSensorPrincipal = 34;   // Canal 1 (Divisor 15k/10k)
const int pinSensorSecundario = 35;  // Canal 2 (Divisor 10k/10k)

void setup() {
  // Iniciamos la comunicación serial a 115200 baudios
  Serial.begin(115200);
  
  pinMode(pinSensorPrincipal, INPUT);
  pinMode(pinSensorSecundario, INPUT);
  
  Serial.println("--- Modo Calibración Físico Iniciado ---");
  Serial.println("Mueve los potenciómetros para registrar los límites.");
}

void loop() {
  // Leer los valores analógicos puros (0 - 4095)
  int crudo1 = analogRead(pinSensorPrincipal);
  int crudo2 = analogRead(pinSensorSecundario);

  // Imprimir en columnas para identificar fácilmente los límites
  Serial.print("Sensor 1 (Crudo): ");
  Serial.print(crudo1);
  Serial.print("\t | \t");
  Serial.print("Sensor 2 (Crudo): ");
  Serial.println(crudo2);

  // Pausa de 150ms para que la lectura sea cómoda de leer en pantalla
  delay(150); 
}