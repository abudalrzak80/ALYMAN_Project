import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { prisma } from "@/lib/prisma";
import { stripe } from "@/lib/stripe";
import { getSession } from "@/lib/auth";

const checkoutSchema = z.object({
  coinPackId: z.string().min(1),
});

export async function POST(req: NextRequest) {
  const session = await getSession();
  if (!session) {
    return NextResponse.json({ error: "You must be signed in to buy coins" }, { status: 401 });
  }

  if (!stripe) {
    return NextResponse.json(
      { error: "Payments are not configured yet. Set STRIPE_SECRET_KEY to enable checkout." },
      { status: 503 },
    );
  }

  const body = await req.json().catch(() => null);
  const parsed = checkoutSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ error: "Invalid input" }, { status: 400 });
  }

  const coinPack = await prisma.coinPack.findUnique({ where: { id: parsed.data.coinPackId } });
  if (!coinPack || !coinPack.active) {
    return NextResponse.json({ error: "Coin pack not found" }, { status: 404 });
  }

  const appUrl = process.env.NEXT_PUBLIC_APP_URL ?? "http://localhost:3000";

  const checkoutSession = await stripe.checkout.sessions.create({
    mode: "payment",
    payment_method_types: ["card"],
    line_items: [
      {
        price_data: {
          currency: coinPack.currency,
          unit_amount: coinPack.priceCents,
          product_data: {
            name: `${coinPack.name} — ${coinPack.coins} coins`,
          },
        },
        quantity: 1,
      },
    ],
    success_url: `${appUrl}/wallet?success=1`,
    cancel_url: `${appUrl}/wallet?canceled=1`,
    metadata: {
      userId: session.userId,
      coinPackId: coinPack.id,
    },
  });

  await prisma.payment.create({
    data: {
      userId: session.userId,
      coinPackId: coinPack.id,
      status: "PENDING",
      stripeCheckoutSession: checkoutSession.id,
    },
  });

  return NextResponse.json({ url: checkoutSession.url });
}
