import { NextRequest, NextResponse } from "next/server";
import { extractTokensFromSnippets, renderDesignMarkdown } from "@/lib/extractor";

export async function POST(request: NextRequest) {
  try {
    const body = (await request.json()) as {
      projectName?: string;
      tailwindConfig?: string;
      globalsCss?: string;
      componentSource?: string;
    };
    const tokens = extractTokensFromSnippets(body);
    const markdown = renderDesignMarkdown(tokens);
    return NextResponse.json({ tokens, markdown });
  } catch {
    return NextResponse.json({ error: "Invalid JSON payload" }, { status: 400 });
  }
}
