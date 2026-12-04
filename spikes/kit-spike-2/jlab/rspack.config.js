// The host's build: JupyterLab's own recipe for its core application (jupyterlab/staging/webpack.config.js),
// cut to what this shell needs. The host is a Module Federation container named CORE_FEDERATION whose share
// scope offers the singletons a prebuilt extension expects to find; it bundles no plugin.
const path = require("path");
const rspack = require("@rspack/core");
const pkg = require("./package.json");

const DEMO = Boolean(process.env.DEMO);
const shared = {};
for (const name of pkg.jupyterlab.singletonPackages) {
  const version = require(`${name}/package.json`).version;
  shared[name] = { singleton: true, requiredVersion: `^${version}`, version };
}

module.exports = {
  mode: "production",
  context: __dirname,
  entry: { main: "./src/bootstrap.ts" },
  output: {
    path: path.resolve(__dirname, DEMO ? "demo" : "dist"),
    filename: "[name].[contenthash].js",
    publicPath: "auto",
    clean: true,
  },
  resolve: { extensions: [".ts", ".tsx", ".js"] },
  module: {
    rules: [
      { test: /\.(?:ts|tsx)$/, exclude: /node_modules/, loader: "builtin:swc-loader", options: { detectSyntax: "auto", jsc: { transform: { react: { runtime: "automatic" } } } } },
      { test: /\.css$/, type: "css/auto" },
      { test: /\.m?js$/, resolve: { fullySpecified: false } },
      // @jupyterlab/ui-components, which @jupyterlab/application imports, needs JupyterLab's asset rules.
      { test: /\.svg$/, issuer: /\.css$/, type: "asset/inline" },
      { test: /\.svg$/, issuer: /\.js$/, type: "asset/source" },
      { test: /\.(woff2?|ttf|eot)$/, type: "asset/resource" },
    ],
  },
  plugins: [
    new rspack.container.ModuleFederationPluginV1({
      name: "CORE_FEDERATION",
      library: { type: "var", name: ["_JUPYTERLAB", "CORE_LIBRARY_FEDERATION"] },
      shared,
    }),
    new rspack.HtmlRspackPlugin({ template: "./index.html", inject: "body" }),
    new rspack.DefinePlugin({ __DEMO__: JSON.stringify(DEMO) }),
  ],
  performance: { hints: false },
};
