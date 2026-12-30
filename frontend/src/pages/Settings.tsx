import {
  Settings as SettingsIcon,
  Mail,
  BrainCircuit,
  ShieldCheck
} from "lucide-react";

import {
  useState
} from "react";

import Button from "../components/common/Button";

export default function Settings() {

  const [
    emailAlerts,
    setEmailAlerts
  ] = useState(true);

  const [
    mediumAlerts,
    setMediumAlerts
  ] = useState(false);

  const [
    cooldown,
    setCooldown
  ] = useState("60");

  return (
    <div>

      <div className="page-introduction">

        <div className="page-introduction__icon">
          <SettingsIcon size={18} />
        </div>

        <div>
          <h1 className="page-title">
            Settings
          </h1>

          <p className="page-description">
            Configure analysis behavior and
            notification preferences.
          </p>
        </div>

      </div>

      <section className="settings-section">

        <div className="settings-section__header">

          <BrainCircuit size={17} />

          <div>
            <h2>
              Analysis
            </h2>

            <p>
              Runtime analysis settings are controlled
              by the backend configuration.
            </p>
          </div>

        </div>

        <div className="settings-row">

          <div>
            <strong>
              Multi-method anomaly detection
            </strong>

            <span>
              Combine statistical and ML detection
              evidence when dataset characteristics
              support it.
            </span>
          </div>

          <div className="settings-status">
            Enabled
          </div>

        </div>

        <div className="settings-row">

          <div>
            <strong>
              LLM explanation
            </strong>

            <span>
              Generate summaries only from structured
              analytical evidence.
            </span>
          </div>

          <div className="settings-status">
            Configured server-side
          </div>

        </div>

      </section>

      <section className="settings-section">

        <div className="settings-section__header">

          <Mail size={17} />

          <div>
            <h2>
              Email alerts
            </h2>

            <p>
              Configure notifications for important
              anomaly events.
            </p>
          </div>

        </div>

        <div className="settings-row">

          <div>
            <strong>
              Enable anomaly alerts
            </strong>

            <span>
              Send alerts for high and critical
              anomalies.
            </span>
          </div>

          <label className="toggle">
            <input
              type="checkbox"
              checked={emailAlerts}
              onChange={(event) =>
                setEmailAlerts(
                  event.target.checked
                )
              }
            />

            <span />
          </label>

        </div>

        <div className="settings-row">

          <div>
            <strong>
              Medium severity alerts
            </strong>

            <span>
              Include medium-severity events in email
              notifications.
            </span>
          </div>

          <label className="toggle">
            <input
              type="checkbox"
              checked={mediumAlerts}
              onChange={(event) =>
                setMediumAlerts(
                  event.target.checked
                )
              }
            />

            <span />
          </label>

        </div>

        <div className="settings-row">

          <div>
            <strong>
              Alert cooldown
            </strong>

            <span>
              Minimum time before the same anomaly
              can trigger another notification.
            </span>
          </div>

          <select
            className="settings-select"
            value={cooldown}
            onChange={(event) =>
              setCooldown(
                event.target.value
              )
            }
          >
            <option value="30">
              30 minutes
            </option>

            <option value="60">
              1 hour
            </option>

            <option value="180">
              3 hours
            </option>

            <option value="360">
              6 hours
            </option>

            <option value="1440">
              24 hours
            </option>
          </select>

        </div>

      </section>

      <section className="settings-section">

        <div className="settings-section__header">

          <ShieldCheck size={17} />

          <div>
            <h2>
              Security
            </h2>

            <p>
              Upload and credential handling follows
              server-side configuration.
            </p>
          </div>

        </div>

        <div className="settings-row">

          <div>
            <strong>
              API credentials
            </strong>

            <span>
              LLM and SMTP secrets are loaded from
              environment variables and are never
              stored in the browser.
            </span>
          </div>

          <div className="settings-status">
            Environment managed
          </div>

        </div>

      </section>

      <div className="settings-actions">

        <Button>
          Save preferences
        </Button>

      </div>

    </div>
  );
}