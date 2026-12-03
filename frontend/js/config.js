// Where the page gets its data from.
// useMocks: false -> the Django API under apiBaseUrl, on the same address as
//                    the page (nginx on the server, dev_server.py locally),
// useMocks: true  -> JSON files from mocks/ (frontend work without a backend).
//
// Paths are relative to the page (no leading "/"), so the site works both at
// the root of a domain and under a sub-path, e.g. example.com/pracownia-stolarska/.
export const config = {
  useMocks: false,
  apiBaseUrl: "api/",
  mocksBaseUrl: "mocks/",
  // Temporary, until the backend has /api/reviews/ (step 4): the demo site
  // (demo_mode) shows mocks/reviews.json. A client's site never does.
  demoMockReviews: true,
};
