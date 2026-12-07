use serde::{Deserialize, Serialize};
use serde_json::Value;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ColumnDef {
    pub name: String,
    pub data_type: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SchemaCheckRequest {
    pub schema: Vec<ColumnDef>,
    pub row: Value,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ValidationReport {
    pub is_valid: bool,
    pub errors: Vec<String>,
}

pub fn validate_row_against_schema(req: SchemaCheckRequest) -> ValidationReport {
    let mut errors = Vec::new();

    if let Value::Object(row_obj) = &req.row {
        for col in &req.schema {
            match row_obj.get(&col.name) {
                Some(val) => {
                    let is_valid_type = match col.data_type.as_str() {
                        "int" => val.is_i64() || val.is_u64(),
                        "float" => val.is_f64() || val.is_i64() || val.is_u64(),
                        "string" => val.is_string(),
                        "bool" => val.is_boolean(),
                        _ => true,
                    };
                    if !is_valid_type {
                        errors.push(format!("Column '{}' expected type '{}' but got {:?}", col.name, col.data_type, val));
                    }
                }
                None => {
                    errors.push(format!("Missing required column: '{}'", col.name));
                }
            }
        }
    } else {
        errors.push("Row must be a JSON object".to_string());
    }

    ValidationReport {
        is_valid: errors.is_empty(),
        errors,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_valid_row() {
        let req = SchemaCheckRequest {
            schema: vec![
                ColumnDef { name: "id".to_string(), data_type: "int".to_string() },
                ColumnDef { name: "name".to_string(), data_type: "string".to_string() },
            ],
            row: json!({"id": 1, "name": "Alice"}),
        };
        let report = validate_row_against_schema(req);
        assert!(report.is_valid);
    }

    #[test]
    fn test_missing_column() {
        let req = SchemaCheckRequest {
            schema: vec![
                ColumnDef { name: "id".to_string(), data_type: "int".to_string() },
                ColumnDef { name: "name".to_string(), data_type: "string".to_string() },
            ],
            row: json!({"id": 1}),
        };
        let report = validate_row_against_schema(req);
        assert!(!report.is_valid);
        assert_eq!(report.errors[0], "Missing required column: 'name'");
    }

    #[test]
    fn test_wrong_type() {
        let req = SchemaCheckRequest {
            schema: vec![
                ColumnDef { name: "id".to_string(), data_type: "int".to_string() },
            ],
            row: json!({"id": "not-an-int"}),
        };
        let report = validate_row_against_schema(req);
        assert!(!report.is_valid);
        assert!(report.errors[0].contains("expected type 'int'"));
    }
}