// Where the page gets its data from.
// useMocks: true  -> JSON files from mocks/ (no backend needed),
// useMocks: false -> the Django API under apiBaseUrl (step 6).
export const config = {
  useMocks: true,
  apiBaseUrl: "/api/",
  mocksBaseUrl: "mocks/",
};
