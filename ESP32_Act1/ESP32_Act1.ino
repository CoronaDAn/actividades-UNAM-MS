// =========================================================================
// SISTEMA DE SEGURIDAD APPS (Fórmula SAE T.4.2)
// =========================================================================

const int pinSensorPrincipal = 34;   // Divisor de 15k/10k
const int pinSensorSecundario = 35;  // Divisor de 10k/10k
const int pinInterrupcion = 2;       // LED azul integrado (Señal de corte)

// --- CALIBRACIÓN DE LÍMITES OPERATIVOS REALES ---
// Definimos un nuevo mínimo eléctrico para el pedal en reposo normal (cero vivo)
const int MIN_SENSOR_1 = 250;   // Lectura cruda estimada con pedal suelto
const int MAX_SENSOR_1 = 3500;  // Valor máximo real calibrado física o eléctricamente

const int MIN_SENSOR_2 = 200;   // Lectura cruda estimada con pedal suelto
const int MAX_SENSOR_2 = 2800;  // Valor máximo real calibrado física o eléctricamente

// --- UMBRAL DE DETECCIÓN DE CABLE ROTO ---
// Si la lectura cae por debajo de este valor, implica desconexión física total
const int UMBRAL_DESCONEXION = 80; 

unsigned long tiempoInicioFalla = 0;
bool fallaActiva = false;
bool motorApagado = false;           

const int TIEMPO_MAXIMO_FALLA = 100; // Tolerancia de 100 milisegundos
const int TOLERANCIA_ERROR = 10;     // Discrepancia máxima del 10%

void setup() {
  // Inicialización serial optimizada a alta velocidad
  Serial.begin(115200); 
  
  pinMode(pinSensorPrincipal, INPUT);
  pinMode(pinSensorSecundario, INPUT);
  
  pinMode(pinInterrupcion, OUTPUT);
  digitalWrite(pinInterrupcion, LOW); // LED apagado = Sistema Operando
}

void loop() {
  // 1. Lectura inmediata de los canales analógicos
  int valorCrudo1 = analogRead(pinSensorPrincipal);
  int valorCrudo2 = analogRead(pinSensorSecundario);

  // 2. DIAGNÓSTICO DE DESCONEXIÓN (CABLE ROTO / ABIERTO)
  // Si cualquiera de los sensores cae por debajo del umbral de seguridad,
  // ocurre un corte inmediato de emergencia sin esperar los 100ms.
  if (valorCrudo1 < UMBRAL_DESCONEXION || valorCrudo2 < UMBRAL_DESCONEXION) {
    motorApagado = true;
    digitalWrite(pinInterrupcion, HIGH);
  }

// 3. CONTROL DE BLOQUEO DE SEGURIDAD (TRAMPA INFINITA)
  if (motorApagado) {
    Serial.println("\n*** SISTEMA CONGELADO POR SEGURIDAD ***");
    Serial.println("*** PRESIONA EL BOTON RESET (EN) EN EL ESP32 PARA REINICIAR ***\n");
    
    // El procesador se queda atrapado aquí para siempre. 
    // Deja de imprimir datos y es imposible que el motor vuelva a encender por error.
    while (true) {
      delay(1000); 
    }
  }

  // 4. MAPEO DINÁMICO DESDE EL CERO VIVO
  // El 0% ahora corresponde a mis mínimos mecánicos configurados, no al cero eléctrico
  int porcentaje1 = map(valorCrudo1, MIN_SENSOR_1, MAX_SENSOR_1, 0, 100);
  int porcentaje2 = map(valorCrudo2, MIN_SENSOR_2, MAX_SENSOR_2, 0, 100);

  // Acotamos el rango para proteger la lógica de control contra picos transitorios
  porcentaje1 = constrain(porcentaje1, 0, 100);
  porcentaje2 = constrain(porcentaje2, 0, 100);

  // 5. EVALUACIÓN DE DISCREPANCIA ENTRE CANALES
  int diferencia = abs(porcentaje1 - porcentaje2);

  // 6. CONTROL TIEMPO-DEPENDIENTE PARA LA REGLA T.4.2
  if (diferencia > TOLERANCIA_ERROR) {
    if (!fallaActiva) {
      tiempoInicioFalla = millis(); 
      fallaActiva = true;
    } 
    else if (millis() - tiempoInicioFalla > TIEMPO_MAXIMO_FALLA) {
      motorApagado = true; 
      digitalWrite(pinInterrupcion, HIGH); // Activa el pin de corte definitivo
    }
  } else {
    fallaActiva = false;
  }

// 7. Visual
  Serial.print("Pedal 1: "); 
  Serial.print(porcentaje1); 
  Serial.print("% \t|\t ");
  
  Serial.print("Pedal 2: "); 
  Serial.print(porcentaje2); 
  Serial.print("% \t|\t ");
  
  Serial.print("Diff: "); 
  Serial.print(diferencia); 
  Serial.print("% \t|\t ");
  
  Serial.print("Estado: ");
  Serial.println(motorApagado ? "APAGADO (FALLA)" : "OK");

  delay(50); 
}