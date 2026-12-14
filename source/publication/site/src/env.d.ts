/// <reference types="vite/client" />

declare const __DEEP20_CANONICAL_URL__: string;
declare const __DEEP20_ROUTE_METADATA__: readonly import("./lib/route-metadata").RouteMetadata[];

declare module "virtual:chart-renderer-url" {
  const url: string;
  export default url;
}
