/** @odoo-module **/

import { Component, useState, onWillUpdateProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class NepaliBSDateField extends Component {
    static template = "nepali_date.NepaliBSDateField";
    static props = {
        ...standardFieldProps,
        placeholder: { type: String, optional: true },
    };

    setup() {
        this.state = useState({ value: this.props.value || "" });

        // keep local input in sync when record value changes
        onWillUpdateProps((nextProps) => {
            if (nextProps.value !== this.props.value) {
                this.state.value = nextProps.value || "";
            }
        });
    }

    onInput(ev) {
        this.state.value = ev.target.value;
    }

    onBlur() {
        const v = (this.state.value || "").trim();

        // 1) normal way (preferred) – provided by standardFieldProps
        if (typeof this.props.update === "function") {
            this.props.update(v);
            return;
        }

        // 2) fallback (in case widget not wrapped correctly)
        if (this.props.record && this.props.name) {
            this.props.record.update({ [this.props.name]: v });
        }
    }
}

registry.category("fields").add("nepali_bs_date", {
    component: NepaliBSDateField,
    supportedTypes: ["char"],
});
