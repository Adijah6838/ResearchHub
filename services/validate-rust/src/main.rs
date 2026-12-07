mod validator;

use axum::{
    routing::post,
    Json, Router,
};
use std::net::SocketAddr;
use validator::{SchemaCheckRequest, ValidationReport, validate_row_against_schema};

async fn validate_handler(Json(payload): Json<SchemaCheckRequest>) -> Json<ValidationReport> {
    let report = validate_row_against_schema(payload);
    Json(report)
}

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/api/validate", post(validate_handler));

    let addr = SocketAddr::from(([127, 0, 0, 1], 8089));
    println!("validate_engine listening on {}", addr);

    let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}