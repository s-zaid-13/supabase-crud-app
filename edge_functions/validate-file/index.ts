import "@supabase/functions-js/edge-runtime.d.ts";
import { withSupabase } from "@supabase/server";

const ALLOWED_TYPES = [
  "image/png",
  "image/jpeg",
  "application/pdf",
  "text/plain",
  "text/csv",
];

const MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024;

export default {
  fetch: withSupabase({ auth: ["publishable", "secret"] }, async (req) => {
    if (req.method !== "POST") {
      return Response.json({ error: "Only POST requests are supported" }, { status: 405 });
    }

    const { filename, file_type, file_size } = await req.json();

    if (!filename || !file_type || file_size === undefined) {
      return Response.json(
        { error: "filename, file_type, and file_size are required" },
        { status: 400 },
      );
    }

    if (!ALLOWED_TYPES.includes(file_type)) {
      return Response.json({ error: `File type ${file_type} is not allowed` }, { status: 422 });
    }

    if (file_size > MAX_FILE_SIZE_BYTES) {
      return Response.json({ error: "File exceeds the 10MB size limit" }, { status: 422 });
    }

    const extension = filename.includes(".") ? filename.split(".").pop() : "unknown";

    return Response.json({
      valid: true,
      extension,
      checked_at: new Date().toISOString(),
    });
  }),
};