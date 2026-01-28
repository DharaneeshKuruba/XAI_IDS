use actix_web::{web, App, HttpServer, Responder, HttpResponse, post, get};
use actix_cors::Cors;
use serde::{Deserialize, Serialize};
use serde_json::json;
use reqwest::Client;

#[derive(Deserialize)]
struct PredictRequest {
    data: serde_json::Value,
}

#[derive(Serialize)]
struct PredictResponse {
    prediction: i32,
    probability: f32,
    top_shap: serde_json::Value,
}

struct AppState {
    http_client: Client,
}

#[post("/predict")]
async fn predict(req: web::Json<PredictRequest>, data: web::Data<AppState>) -> impl Responder {
    let obj = req.data.as_object();
    if obj.is_none() {
        return HttpResponse::BadRequest().body("data must be an object");
    }
    
    // Mock prediction for demonstration
    let pred = 1;  
    let prob = 0.75f32;
    
    // Call explain service
    let client = &data.http_client;
    let explain_payload = json!({"data": obj.unwrap().clone(), "top_k": 8});
    let res = client.post("http://127.0.0.1:8700/explain")
        .json(&explain_payload)
        .send()
        .await;
    let top_shap = match res {
        Ok(r) => r.json::<serde_json::Value>().await.ok().and_then(|j| j.get("top_shap").cloned()).unwrap_or(json!([])),
        Err(_) => json!([])
    };
    let resp = PredictResponse { prediction: pred, probability: prob, top_shap };
    HttpResponse::Ok().json(resp)
}

#[get("/health")]
async fn health() -> impl Responder {
    HttpResponse::Ok().json(json!({"status": "ok"}))
}

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    let client = reqwest::Client::new();
    let app_data = web::Data::new(AppState { 
        http_client: client 
    });

    println!("🚀 Rust server listening on http://127.0.0.1:8080");
    HttpServer::new(move || {
        let cors = Cors::default()
            .allow_any_origin()
            .allow_any_method()
            .allow_any_header();
        
        App::new()
            .wrap(cors)
            .app_data(app_data.clone())
            .service(health)
            .service(predict)
    })
    .bind(("127.0.0.1", 8080))?
    .run()
    .await
}
