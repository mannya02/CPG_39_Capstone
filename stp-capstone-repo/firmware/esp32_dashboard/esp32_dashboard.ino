#include <WiFi.h>
#include <WebServer.h>

WebServer server(80);
HardwareSerial mySerial(2);

// Set your own Wi-Fi credentials before uploading. Do not commit real credentials.
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

String webpage = R"rawliteral(
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Water Quality Monitor</title>

<style>
*{
    margin:0;
    padding:0;
    box-sizing:border-box;
    font-family:Segoe UI,Arial,sans-serif;
}

body{
    background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);
    min-height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
}

.container{
    width:95%;
    max-width:900px;
}

.title{
    color:white;
    text-align:center;
    font-size:38px;
    font-weight:bold;
    margin-bottom:30px;
}

.cards{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
    gap:20px;
}

.card{
    background:white;
    border-radius:20px;
    padding:25px;
    box-shadow:0 10px 30px rgba(0,0,0,.35);
    transition:.3s;
}

.card:hover{
    transform:translateY(-8px);
}

.icon{
    font-size:42px;
}

.label{
    margin-top:10px;
    color:#666;
    font-size:18px;
}

.value{
    margin-top:15px;
    font-size:34px;
    font-weight:bold;
    color:#2196F3;
}

.status{
    margin-top:30px;
    background:white;
    border-radius:20px;
    padding:25px;
    text-align:center;
    box-shadow:0 10px 30px rgba(0,0,0,.35);
}

.status h2{
    color:#444;
}

.status p{
    font-size:32px;
    margin-top:15px;
    font-weight:bold;
    color:green;
}

.footer{
    text-align:center;
    color:white;
    margin-top:25px;
    opacity:.8;
}
</style>

</head>

<body>

<div class="container">

<div class="title">
💧 Water Quality Monitoring System
</div>

<div class="cards">

<div class="card">
<div class="icon">🌡️</div>
<div class="label">Temperature</div>
<div class="value" id="temp">-- °C</div>
</div>

<div class="card">
<div class="icon">💧</div>
<div class="label">TDS</div>
<div class="value" id="tds">-- ppm</div>
</div>

<div class="card">
<div class="icon">🌊</div>
<div class="label">Turbidity</div>
<div class="value" id="turbidity">--</div>
</div>

<div class="card">
<div class="icon">🧪</div>
<div class="label">pH Level</div>
<div class="value" id="ph">--</div>
</div>


<div class="card">
    <div class="icon">🧫</div>
    <div class="label">TSS</div>
    <div class="value" id="tss">-- mg/L</div>
</div>

<div class="card">
    <div class="icon">⚗️</div>
    <div class="label">COD</div>
    <div class="value" id="cod">-- mg/L</div>
</div>

<div class="card">
    <div class="icon">🔬</div>
    <div class="label">BOD</div>
    <div class="value" id="bod">-- mg/L</div>
</div>


<div class="card">
    <div class="icon">💎</div>
    <div class="label">Water Quality Index (WQI)</div>
    <div class="value" id="wqi">--</div>
    <div class="label" id="wqiClass">Calculating...</div>
</div>

</div>

<!--  <div class="status">
<h2>Water Status</h2>
<p id="status">Checking...</p>
</div> -->

</div>

<script>

function updateData()
{
    fetch("/data")
    .then(response=>response.json())
    .then(data=>{

    document.getElementById("temp").innerHTML=data.temperature+" °C";
    document.getElementById("tds").innerHTML=data.tds+" ppm";
    document.getElementById("turbidity").innerHTML=data.turbidity;
    document.getElementById("ph").innerHTML=data.ph;

    let turbidityStatus = String(data.turbidity).trim();
    let tss = 0;
    if(turbidityStatus =="Excellent")
    {
        tss=7;
    }
    else if(turbidityStatus =="Good")
    {
        tss=10;
    }
    else if(turbidityStatus =="Moderate")
    {
        tss=36;
    }
    else if(turbidityStatus =="Poor")
    {
        tss=48;
    }
    else if(turbidityStatus =="Very Dirty")
    {
        tss=136;
    }

    let cod = 52.5 + (1.81 * tss);

    let bod = 0.25 * cod;

    document.getElementById("tss").innerHTML=tss+" mg/L";
    document.getElementById("cod").innerHTML=cod.toFixed(2)+" mg/L";
    document.getElementById("bod").innerHTML=bod.toFixed(2)+" mg/L";
    let Q_ph;

    if(data.ph >= 7)
    {
        Q_ph = ((data.ph - 7) / 1.4) * 100;
    }
    else
    {
        Q_ph = ((7 - data.ph) / 0.5) * 100;
    }
    let Q_temp = (data.temperature / 30) * 100;

    let Q_tds = (data.tds / 2100) * 100;

    let Q_turb = 0;

    if(turbidityStatus == "Excellent")
    {
        Q_turb = 10;
    }
    else if(turbidityStatus == "Good")
    {
        Q_turb = 30;
    }
    else if(turbidityStatus == "Moderate")
    {
        Q_turb = 60;
    }
    else if(turbidityStatus == "Poor")
    {
        Q_turb = 100;
    }
    else if(turbidityStatus == "Very Dirty")
    {
        Q_turb = 150;
    }
    let WQI = (0.30 * Q_ph) + (0.15 * Q_temp) + (0.20 * Q_tds) + (0.35 * Q_turb);

    let wqiClass = "";
    let wqiColor = "";
    if(WQI <= 25)
    {
        wqiClass = "Excellent";
        wqiColor = "green";
    }
    else if(WQI <= 50)
    {
        wqiClass = "Good";
        wqiColor = "#2196F3";
    }
    else if(WQI <= 75)
    {
        wqiClass = "Poor";
        wqiColor = "orange";
    }
    else if(WQI <= 100)
    {
        wqiClass = "Very Poor";
        wqiColor = "#e67e22";
    }
    else
    {
        wqiClass = "Unsuitable";
        wqiColor = "red";
    }

    document.getElementById("wqi").innerHTML = WQI.toFixed(2);
    document.getElementById("wqi").style.color = wqiColor;

    document.getElementById("wqiClass").innerHTML = wqiClass;
    document.getElementById("wqiClass").style.color = wqiColor;
});
}

setInterval(updateData,1000);
updateData();

</script>

</body>
</html>
)rawliteral";

char received[50];
int indexx = 0;
float turbidity, tds, temperature, pH;


void handleRoot() 
{
  server.send(200, "text/html", webpage);
}

void handleSend() 
{

    String turb;

    switch((int)turbidity)
    {
        case 1: turb="Excellent"; break;
        case 2: turb="Good"; break;
        case 3: turb="Moderate"; break;
        case 4: turb="Poor"; break;
        default: turb="Very Dirty";
    }

    String json="{";
    json+="\"temperature\":"+String(temperature,1)+",";
    json+="\"tds\":"+String(tds,0)+",";
    json+="\"turbidity\":\""+turb+"\",";
    json+="\"ph\":"+String(pH,2);
    json+="}";

    server.send(200,"application/json",json);
}
void setup() {
  Serial.begin(115200);
  mySerial.begin(9600, SERIAL_8N1, 16, 17);

  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) 
  {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected!");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());

  server.on("/", handleRoot);
  server.on("/data", handleSend);
  
  server.begin();

}

void loop() 
{
  server.handleClient();
  if(mySerial.available()>0) 
  {
    while (mySerial.available())
    {
      char c=mySerial.read();
      if(c=='\n')
      {
        received[indexx] = '\0';
        indexx = 0;
        
        char *ptr = received;
        char *token;
        token = strsep(&ptr, ",");
        temperature = atof(token);
        
        token = strsep(&ptr, ",");
        tds = atof(token);

        token = strsep(&ptr, ",");
        turbidity = atof(token);

        token=strsep(&ptr, ",");
        pH=atof(token);
        for(int i = 0; i < sizeof(received); i++)
        {
            received[i] = 0;
        }
        break;
      }
      else if (c != '\r' && indexx < sizeof(received) - 1)
      {
        received[indexx++] = c;
      }
      delay(1);
    }
  }
}
