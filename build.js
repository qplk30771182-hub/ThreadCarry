const fs=require("node:fs");
fs.writeFileSync("ThreadCarry.html",fs.readFileSync("index.html","utf8").replace('<script src="core.js"></script>',()=>"<script>"+fs.readFileSync("core.js","utf8")+"</script>"));
