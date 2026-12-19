/// <reference types="vite/client" />
/// <reference types="@dcloudio/types" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string
  readonly VITE_SHARE_SOURCE_PARAM?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
