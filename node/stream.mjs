// Print one subscription as JSON lines with the built-in Node.js 22+ WebSocket.
//
//   node node/stream.mjs
//   node node/stream.mjs '{"op":"subscribe","preset":"majors-context"}'
//
// Set COCHAIN_KEY for higher limits. See https://cochain.cc/docs/reference.

const command = process.argv[2]
  ? JSON.parse(process.argv[2])
  : { op: "subscribe", preset: "hl-pending", sample_ms: 1000 };
const key = process.env.COCHAIN_KEY;
const ws = new WebSocket("wss://tyo1.cochain.cc/v1/stream", {
  protocols: ["cochain.v1"],
  headers: key ? { Authorization: `Bearer ${key}` } : {}
});
ws.binaryType = "arraybuffer";
ws.onmessage = (e) => {
  if (typeof e.data !== "string") return console.error(`# binary frame of ${e.data.byteLength} bytes`);
  const m = JSON.parse(e.data);
  if (m.op === "hello") return ws.send(JSON.stringify(command));
  if (m.op === "error") {
    console.error("Subscription error:", m);
    process.exitCode = 1;
    return ws.close();
  }
  if (m.op) return console.error(`# ${m.op}: ${e.data}`);
  // Printing the original text preserves order IDs and timestamps larger than 2^53.
  console.log(e.data);
};
ws.onerror = () => {
  console.error("WebSocket connection failed.");
  process.exitCode = 1;
};
ws.onclose = (e) => console.error(`# closed: ${e.code} ${e.reason}`);
