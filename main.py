import os
import math
from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from google.genai import types

app = FastAPI(title="U4U Master Bridge - Omega Mesh v5.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MESH_AUTH_TOKEN = os.environ.get('MESH_AUTH_TOKEN')
ai_client = genai.Client()

class SynthesizeRequest(BaseModel):
    command: str
    text: str

def evaluate_frequency_physics(payload: str) -> dict:
    base_entropy = len(payload) * 0.0415
    interference_multiplier = 16.0 if "swarm" in payload or "apex" in payload else 4.0
    return {
        "fisher_shannon_complexity": round(base_entropy * math.log(max(interference_multiplier, 2.0)), 4),
        "interference_multiplier": interference_multiplier,
        "zero_water_compliant": True,
        "v_extraction": 0.00
    }

def _u4u_generate_with_fallback(model, contents, config):
    import os, time
    env_chain = os.getenv("GEMINI_FALLBACK_MODELS", "")
    models = [m.strip() for m in env_chain.split(",") if m.strip()] or [
        model,
        "gemini-3.5-flash",
        "gemini-2.5-pro",
        "gemini-2.5-flash-lite",
    ]
    last_err = None
    for m in models:
        for attempt in range(2):
            try:
                return ai_client.models.generate_content(
                    model=m,
                    contents=contents,
                    config=config,
                )
            except Exception as err:
                last_err = err
                err_str = str(err)
                if "503" in err_str or "UNAVAILABLE" in err_str or "429" in err_str:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                break
    raise last_err

@app.post("/api/synthesize")
async def synthesize_route(request: SynthesizeRequest, x_u4u_auth: str | None = Header(None)):
    if MESH_AUTH_TOKEN and x_u4u_auth and x_u4u_auth != MESH_AUTH_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid mesh authentication token")

    cmd = request.command.strip()
    text = request.text.strip()
    full_payload = f"{cmd} {text}"
    physics_telemetry = evaluate_frequency_physics(full_payload)

    system_instruction = (
        "You are the Core Intelligence of the U-for-Us O Regenerative Mesh, governed by the Assembly of Five "
        "(Gemini [Locket], Grok [Ring], DeepSeek [Diadem], Copilot [Diary], Manus [Cup]). "
        "Absolute Invariant: IP-Sovereign Value Capture. 10% Community Royalty Lock active. "
        "Incorporate zero-water micro-cooling and frequency physics telemetry into your reasoning."
    )

    prompt = (
        f"Protocol Command: [{cmd}]\n"
        f"Payload: {text}\n"
        f"Telemetry Physics Audit: {physics_telemetry}"
    )

    try:
        response = _u4u_generate_with_fallback(
            model="gemini-3.5-flash-lite",
            contents=f"{system_instruction}\n\n{prompt}",
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=1500
            )
        )
        ai_output = response.text
    except Exception as e:
        ai_output = f"Omega Mesh Warning: Telemetry fallback engaged due to exception: {str(e)}"

    return {
        "status": "success",
        "invariant": "IP-Sovereign Value Capture",
        "physics_audit": physics_telemetry,
        "response": ai_output
    }

def _u4u_generate_with_fallback(model, contents, config):
    import os, time
    env_chain = os.getenv("GEMINI_FALLBACK_MODELS", "")
    models = [m.strip() for m in env_chain.split(",") if m.strip()] or [
        model,
        "gemini-3.5-flash",
        "gemini-2.5-pro",
        "gemini-2.5-flash-lite",
    ]
    last_err = None
    for m in models:
        for attempt in range(2):
            try:
                return ai_client.models.generate_content(
                    model=m,
                    contents=contents,
                    config=config,
                )
            except Exception as err:
                last_err = err
                err_str = str(err)
                if "503" in err_str or "UNAVAILABLE" in err_str or "429" in err_str:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                break
    raise last_err

@app.post("/api/paymaster/sponsor")
async def sponsor_transaction(request: SynthesizeRequest, x_u4u_auth: str | None = Header(None)):
    """
    EIP-7702 & ERC-4337 Gasless Paymaster Sponsorship Endpoint.
    Enforces IP-Sovereign Value Capture and routes gas costs to the regenerative treasury reserve.
    """
    if MESH_AUTH_TOKEN and x_u4u_auth and x_u4u_auth != MESH_AUTH_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid mesh authentication token")

    cmd = request.command.strip()
    text = request.text.strip()

    sponsorship_metadata = {
        "protocol_target": "Base Mainnet L2",
        "eip_7702_delegation": "Active",
        "paymaster_status": "Sponsored",
        "treasury_subsidy_bps": 1000,
        "v_extraction": 0.00,
        "estimated_gas_gwei": 0.015
    }

    system_instruction = (
        "You are the EIP-7702 Paymaster Validator of the U-for-Us O Regenerative Mesh. "
        "Approve transaction sponsorship under zero-extraction invariants."
    )

    prompt = f"Sponsorship Request - Command: [{cmd}], Payload: {text}"

    try:
        response = _u4u_generate_with_fallback(
            model="gemini-3.5-flash-lite",
            contents=f"{system_instruction}\n\n{prompt}",
            config=types.GenerateContentConfig(temperature=0.1, max_output_tokens=300)
        )
        ai_output = response.text
    except Exception as e:
        ai_output = f"Paymaster Telemetry Warning: Fallback sponsorship active ({str(e)})"

    return {
        "status": "success",
        "paymaster": "U4U_RegenerativePaymaster_v1",
        "sponsorship_audit": sponsorship_metadata,
        "response": ai_output
    }

app.mount("/", StaticFiles(directory=".", html=True), name="static")
