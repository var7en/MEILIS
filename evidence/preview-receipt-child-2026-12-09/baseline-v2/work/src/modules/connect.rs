#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ConnectionState {
    NotConfigured,
}

#[derive(Debug, Default)]
pub struct ConnectState;

impl ConnectState {
    pub fn state(&self) -> ConnectionState {
        ConnectionState::NotConfigured
    }

    pub fn label(&self) -> &'static str {
        match self.state() {
            ConnectionState::NotConfigured => "Не подключён",
        }
    }

    pub fn detail(&self) -> &'static str {
        match self.state() {
            ConnectionState::NotConfigured => {
                "Поиск устройств и передача данных пока не реализованы."
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::{ConnectState, ConnectionState};

    #[test]
    fn connect_does_not_claim_a_live_transport() {
        let connect = ConnectState;
        assert_eq!(connect.state(), ConnectionState::NotConfigured);
        assert!(connect.detail().contains("не реализованы"));
    }
}
