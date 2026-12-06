---
type: regex
pattern: "<Routes\\b|<Route\\b[^>]*\\belement=|createBrowserRouter|RouterProvider|\\buseNavigate\\b"
match: not_contains
target:
  source: file
  path: "web/src/App.tsx"
---
None of the version 6 API: `<Routes>`, `element=` on a `<Route>`, data routers, or `useNavigate` (version 5 has `useHistory`).
