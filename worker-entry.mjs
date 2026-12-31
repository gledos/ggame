// 由 Wrangler 随脚本打包，访客请求不额外读取静态文件。
import paths from "./site/no-crawl.json" with { type: "json" };
import { createWorker } from "./worker.mjs";
export { RepoCounts, Referrals } from "./worker.mjs";

export default createWorker(paths);
