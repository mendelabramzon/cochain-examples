// Print a cochain stream with Node 22's built-in WebSocket: no dependencies.
//
//   COCHAIN_KEY=ck_... node stream.mjs
//   node stream.mjs '{"op":"subscribe","channel":"actions.native","networks":["hyperliquid"],"filters":{"min_usd":100000}}'
//
// Every channel, filter and preset: https://cochain.cc/docs/reference

const command = process.argv[2]
  ? JSON.parse(process.argv[2])
  : { op: "subscribe", channel: "actions.decoded", filters: { kinds: ["swap"] } };
const key = process.env.COCHAIN_KEY;
// a browser's WebSocket cannot send headers: the key goes in the address
const url = "wss://cochain.cc/v1/stream" + (key ? `?key=${encodeURIComponent(key)}` : "");

const ws = new WebSocket(url, ["cochain.v1"]);
ws.binaryType = "arraybuffer";
ws.onmessage = (e) => {
  if (typeof e.data !== "string") return console.log(`# a binary frame of ${e.data.byteLength} bytes`);
  const m = JSON.parse(e.data);
  if (m.op === "hello") return ws.send(JSON.stringify(command));
  if (m.op === "error") { console.error("error:", m); return ws.close(); }
  if (m.op) return console.error(`# ${m.op}`);
  console.log(JSON.stringify(m.data ?? m));
};
ws.onclose = (e) => console.error(`# closed: ${e.code} ${e.reason}`);
