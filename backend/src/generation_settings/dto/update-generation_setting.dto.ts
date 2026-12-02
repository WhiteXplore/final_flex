import { PartialType } from '@nestjs/swagger';
import { CreateGenerationSettingDto } from './create-generation_setting.dto';

export class UpdateGenerationSettingDto extends PartialType(CreateGenerationSettingDto) {}
