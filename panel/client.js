/* Original pipe transport, also tested under Node without Adobe. */
(function (scope) {
  "use strict";
  function Client(spawn, exe, notify, clock) {
    this.spawn = spawn; this.exe = exe; this.notify = notify;
    this.clock = clock || Date.now; this.child = null; this.buffer = "";
    this.last = 0; this.started = 0; this.ready = false;
  }
  Client.prototype.start = function () {
    if (this.child) return;
    var self = this;
    this.buffer = ""; this.ready = false; this.started = this.last = this.clock();
    var child;
    try { child = this.spawn(this.exe, [], { windowsHide: true, stdio: ["pipe", "pipe", "pipe"] }); }
    catch (e) { this.notify({event: "fatal", message: "No se pudo iniciar el auxiliar: " + e.message}); return; }
    this.child = child;
    function failure(message) {
      if (self.child !== child) return;
      self.stop(); self.notify({event: "fatal", message: message});
    }
    child.stdout.on("data", function (data) {
      if (self.child !== child) return;
      self.buffer += data.toString("utf8");
      if (self.buffer.length > 65536) return failure("Respuesta demasiado grande del auxiliar.");
      var split;
      while ((split = self.buffer.indexOf("\n")) >= 0) {
        var line = self.buffer.slice(0, split); self.buffer = self.buffer.slice(split + 1);
        try {
          var obj = JSON.parse(line);
          self.last = self.clock();
          if (obj.event === "ready") self.ready = true;
          self.notify(obj);
        } catch (e) { failure("Respuesta inválida del auxiliar."); return; }
      }
    });
    // Drain stderr without retaining frames, media metadata or private paths.
    child.stderr.on("data", function () {});
    child.stdin.on("error", function () { failure("Se perdió la conexión con el auxiliar."); });
    child.on("error", function (e) { failure("Auxiliar no disponible: " + e.message); });
    child.on("exit", function (code) { failure("Auxiliar cerrado (" + code + "). Pulsa Reintentar."); });
    this.send({cmd: "heartbeat"});
  };
  Client.prototype.send = function (command) {
    if (!this.child) return false;
    try { this.child.stdin.write(JSON.stringify(command) + "\n"); return true; }
    catch (e) { this.stop(); this.notify({event:"fatal",message:"Conexión cerrada. Reintenta el auxiliar."}); return false; }
  };
  Client.prototype.tick = function () {
    if (!this.child) return;
    var timeout = this.ready ? 15000 : 45000;
    if (this.clock() - this.last > timeout) {
      this.stop(); this.notify({event:"fatal",message:"Auxiliar sin respuesta; detenido. Pulsa Reintentar."}); return;
    }
    this.send({cmd:"heartbeat"});
  };
  Client.prototype.stop = function () {
    var child = this.child; this.child = null; this.ready = false;
    if (!child) return;
    try { child.stdin.end(JSON.stringify({cmd:"quit"}) + "\n"); } catch (e) {}
    // Terminates our child only; Windows releases camera handles on process exit.
    try { child.kill(); } catch (e) {}
  };
  scope.SpotifyPalmClient = Client;
  if (typeof module !== "undefined" && module.exports) module.exports = Client;
}(typeof window !== "undefined" ? window : global));
